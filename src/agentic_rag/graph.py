from __future__ import annotations

import os
import re
from collections.abc import Callable
from typing import Any, Literal, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph

from .embeddings import build_embeddings
from .llm import build_llm, looks_like_rate_limit_error
from .mcp_client import McpClient
from .rag import build_vectorstore, lexical_retrieve_from_chroma


class AgentState(TypedDict, total=False):
    messages: list[BaseMessage]
    session_id: str
    profile: dict[str, str]
    route: str
    sources: list[dict[str, Any]]


Route = Literal["rag", "tool", "direct"]


def build_graph(
    settings,
    llm: Any | None = None,
    get_embeddings: Callable[[], Any] | None = None,
) -> Any:  # settings is Settings, but keep import-light
    llm = llm or build_llm(settings)

    def _source_display(src: str) -> str:
        """Prefer a stable, readable path (docs-relative when possible)."""

        raw = str(src)
        # Try to shorten absolute paths to docs-relative.
        try:
            docs_root = os.path.abspath(os.path.normpath(str(settings.docs_dir)))
            abs_src = os.path.abspath(os.path.normpath(raw))
            rel = os.path.relpath(abs_src, docs_root)
            if not rel.startswith("..") and rel != os.curdir:
                return rel.replace("\\", "/")
        except Exception:
            pass
        return os.path.basename(raw) or raw

    def _loc_display(meta: dict[str, Any] | None) -> str:
        if not meta:
            return ""
        parts: list[str] = []
        if meta.get("page") is not None:
            parts.append(f"page {meta.get('page')}")
        if meta.get("sheet"):
            parts.append(f"sheet {meta.get('sheet')}")
        if meta.get("slide") is not None:
            parts.append(f"slide {meta.get('slide')}")
        return ", ".join(parts)

    def _format_sources(docs: list[Any]) -> tuple[str, str, list[dict[str, Any]]]:
        """Return (sources_section, context_block, sources_json) built from retrieved docs."""

        # Assign stable ids per *file* (not per chunk).
        file_ids: dict[str, int] = {}
        file_locs: dict[int, set[str]] = {}
        ordered_files: list[tuple[int, str]] = []

        context_parts: list[str] = []

        for d in docs:
            meta = getattr(d, "metadata", {}) or {}
            src = meta.get("source")
            if not src:
                continue

            src_key = str(src)
            if src_key not in file_ids:
                file_ids[src_key] = len(file_ids) + 1
                sid = file_ids[src_key]
                ordered_files.append((sid, src_key))
                file_locs[sid] = set()
            sid = file_ids[src_key]

            loc = _loc_display(meta)
            if loc:
                file_locs[sid].add(loc)

            chunk_text = getattr(d, "page_content", "") or ""
            context_parts.append(f"[SOURCE {sid}]\n{chunk_text}")

        if not ordered_files:
            return "Sources: none", "", []

        sources_json: list[dict[str, Any]] = []
        lines: list[str] = ["Sources:"]
        for sid, src_key in ordered_files:
            locs = sorted(file_locs.get(sid) or set())
            loc_suffix = f" ({'; '.join(locs)})" if locs else ""
            display = _source_display(src_key)
            lines.append(f"- [{sid}] {display}{loc_suffix}")
            sources_json.append(
                {
                    "id": sid,
                    "source": display,
                    "raw_source": src_key,
                    "locations": locs,
                }
            )

        return "\n".join(lines), "\n\n".join(context_parts), sources_json

    def _strip_sources_block(text: str) -> str:
        """Remove any model-generated Sources section.

        We always append our own normalized sources block, so keeping the model's
        copy can cause duplicates.
        """

        if not text:
            return ""
        marker = "\nSources:"
        idx = text.find(marker)
        if idx >= 0:
            return text[:idx].rstrip()
        return text.rstrip()

    def _extractive_cited_answer(question: str, context: str) -> str:
        """Deterministic fallback when the model won't produce citations.

        We quote a few relevant excerpts from CONTEXT and attach citations.
        This ensures the REST/MCP response still uses embedded docs + Chroma.
        """

        q = (question or "").strip()
        q_tokens = {t.lower() for t in re.findall(r"[a-zA-Z0-9_]+", q) if len(t) >= 3}
        if not context.strip():
            return "I can't answer from the embedded documents."

        # Parse context blocks emitted by _format_sources():
        # [SOURCE N]\n<chunk text>
        blocks: list[tuple[int, str]] = []
        cur_id: int | None = None
        cur_lines: list[str] = []
        for line in (context or "").splitlines():
            m = re.match(r"^\[SOURCE\s+(\d+)\]", line.strip())
            if m:
                if cur_id is not None and cur_lines:
                    blocks.append((cur_id, "\n".join(cur_lines).strip()))
                cur_id = int(m.group(1))
                cur_lines = []
                continue
            cur_lines.append(line)
        if cur_id is not None and cur_lines:
            blocks.append((cur_id, "\n".join(cur_lines).strip()))

        if not blocks:
            return "I can't answer from the embedded documents."

        # Score blocks by keyword overlap.
        scored: list[tuple[int, int, str]] = []
        for sid, text in blocks:
            tokens = {
                t.lower() for t in re.findall(r"[a-zA-Z0-9_]+", text) if len(t) >= 3
            }
            score = len(tokens & q_tokens) if q_tokens else 0
            scored.append((score, sid, text))
        scored.sort(key=lambda x: x[0], reverse=True)

        top = [b for b in scored if b[0] > 0][:3] or scored[:2]
        excerpts: list[str] = []
        for _, sid, text in top:
            snippet = " ".join([ln.strip() for ln in text.splitlines() if ln.strip()])
            snippet = snippet[:500].rstrip()
            excerpts.append(f'- [{sid}] "{snippet}"')

        if not excerpts:
            return "I can't answer from the embedded documents."

        return (
            "I couldn't generate a fully narrative answer with citations, but here are the most relevant "
            "excerpts from your embedded documents:\n\n" + "\n".join(excerpts)
        )

    def _get_retriever():
        # Guard against LM Studio single-port swapping. If chat and embeddings hit
        # the same server, each RAG request will trigger model swaps (chat model
        # gets unloaded for embeddings and vice-versa).
        llm_provider = (getattr(settings, "llm_provider", "") or "").lower()
        emb_provider = (getattr(settings, "embeddings_provider", "") or "").lower()
        chat_url = (getattr(settings, "openai_base_url", "") or "").strip()
        emb_url = (
            getattr(settings, "embeddings_base_url", "") or ""
        ).strip() or chat_url

        if (
            llm_provider in {"lmstudio", "openai_compatible"}
            and emb_provider in {"lmstudio", "openai_compatible"}
            and chat_url
            and emb_url
            and emb_url == chat_url
        ):
            raise RuntimeError(
                "RAG requires embeddings, but EMBEDDINGS_BASE_URL points to the same LM Studio endpoint as OPENAI_BASE_URL. "
                "This causes model swapping/ejection on every chat request. To keep BOTH loaded, run a separate embeddings server/port and set EMBEDDINGS_BASE_URL to it, "
                "or set EMBEDDINGS_PROVIDER=hash (offline)."
            )

        embeddings = (
            get_embeddings()
            if get_embeddings is not None
            else build_embeddings(settings)
        )
        vs = build_vectorstore(chroma_dir=settings.chroma_dir, embeddings=embeddings)
        return vs.as_retriever(search_kwargs={"k": 5})

    def supervisor(state: AgentState) -> dict[str, Any]:
        """Route the user request to RAG, MCP tools, or direct answer.

        Docs-first policy: default to RAG for almost all user requests.
        """

        user_msg = next(
            (m for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            None,
        )
        question = (user_msg.content if user_msg else "").strip()
        q = question.lower()

        if not q:
            return {"route": "direct"}

        # Greetings / chit-chat: answer directly.
        if q in {
            "hi",
            "hello",
            "hey",
            "yo",
            "good morning",
            "good afternoon",
            "good evening",
        }:
            return {"route": "direct"}
        if q.startswith("hi ") or q.startswith("hello ") or q.startswith("hey "):
            return {"route": "direct"}

        # Explicit filesystem / repo-browsing intent: use tools.
        tool_keywords = (
            "list files",
            "list directory",
            "read file",
            "open file",
            "search text",
            "find in files",
            "grep",
            "docs_ingest",
            "ingest docs",
            "ingest",
            "index docs",
            "fs_list",
            "fs_read_text",
            "fs_search_text",
        )
        if any(k in q for k in tool_keywords):
            return {"route": "tool"}

        # Default: docs-first RAG.
        return {"route": "rag"}

    def rag_agent(state: AgentState) -> dict[str, Any]:
        user_msg = next(
            (m for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            None,
        )
        question = user_msg.content if user_msg else ""

        docs: list[Any] = []
        retrieval_error: Exception | None = None
        try:
            retriever = _get_retriever()
            # LangChain retrievers are runnables in newer versions.
            if hasattr(retriever, "invoke"):
                docs = retriever.invoke(question)
            else:
                docs = retriever.get_relevant_documents(question)
        except Exception as e:  # noqa: BLE001
            retrieval_error = e
            # Fallback: attempt lexical retrieval over the persisted Chroma documents.
            # This avoids embeddings calls (and therefore avoids LM Studio model swapping)
            # while still grounding answers in your embedded docs with real sources.
            try:
                docs = lexical_retrieve_from_chroma(
                    chroma_dir=settings.chroma_dir, query=question, k=5
                )
            except Exception:
                docs = []

        if retrieval_error is not None and not docs:
            answer = (
                "RAG retrieval is unavailable, so I can't answer from your embedded documents.\n\n"
                "How to fix:\n"
                "- Run embeddings endpoint (LM Studio/OpenAI-compatible) and verify EMBEDDINGS_BASE_URL is reachable\n"
                "- Ensure an *embedding* model is loaded and EMBEDDINGS_MODEL matches GET /v1/models\n"
                "- Ingest documents into Chroma with `agenticrag-ingest` (or the MCP tool `docs_ingest`)\n\n"
                f"Retrieval error: {retrieval_error}"
            )
            return {
                "messages": state["messages"]
                + [AIMessage(content=f"{answer}\n\nSources: none")],
                "sources": [],
            }

        if not docs:
            answer = (
                "No matching embedded documents were retrieved, so I can't cite sources for this answer.\n\n"
                "How to fix:\n"
                "- Make sure your docs are ingested: run `agenticrag-ingest` (or MCP `docs_ingest`)\n"
                "- Verify embeddings are working (server reachable + correct EMBEDDINGS_MODEL)\n"
                "- Try a more specific query that matches your docs"
            )
            return {
                "messages": state["messages"]
                + [AIMessage(content=f"{answer}\n\nSources: none")],
                "sources": [],
            }

        sources_section, context, sources_json = _format_sources(docs)

        citation_re = re.compile(r"\[[1-9][0-9]*\]")

        prompt = [
            SystemMessage(
                content=(
                    "You are a docs-grounded assistant. You MUST answer using ONLY the provided CONTEXT. "
                    "Do not use outside knowledge. If the CONTEXT is insufficient to answer, say you can't answer from the embedded documents and ask to ingest more docs. "
                    "Every factual claim must include at least one citation like [1], [2] matching SOURCE ids. "
                    "Do not invent sources or citations."
                )
            ),
            SystemMessage(content=f"CONTEXT:\n{context}"),
            *state["messages"],
        ]

        try:
            answer = llm.invoke(prompt).content
            answer = _strip_sources_block(str(answer))
        except Exception:  # noqa: BLE001
            answer = _extractive_cited_answer(question, context)

        # If the model didn't include citations, retry once with an even stricter reminder.
        if not citation_re.search(answer):
            reprompt = [
                SystemMessage(
                    content=(
                        "Rewrite the answer using ONLY the CONTEXT above. "
                        "Add citations like [1], [2] to every sentence with factual content. "
                        "If you cannot cite the answer from the CONTEXT, say: 'I can't answer from the embedded documents.'"
                    )
                ),
                *prompt,
            ]
            try:
                answer = llm.invoke(reprompt).content
                answer = _strip_sources_block(str(answer))
            except Exception:  # noqa: BLE001
                answer = _extractive_cited_answer(question, context)

        # If we still don't have citations, refuse to answer to avoid hallucinations.
        if not citation_re.search(answer):
            answer = _extractive_cited_answer(question, context)
        return {
            "messages": state["messages"]
            + [AIMessage(content=f"{answer}\n\n{sources_section}")],
            "sources": sources_json,
        }

    def tool_agent(state: AgentState) -> dict[str, Any]:
        user_msg = next(
            (m for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            None,
        )
        question = user_msg.content if user_msg else ""

        with McpClient(settings.mcp_server_command, settings.mcp_server_args) as mcp:
            tools = mcp.list_tools()

            tool_list = "\n".join([f"- {t.name}: {t.description}" for t in tools])
            plan_prompt = [
                SystemMessage(
                    content=(
                        "You can use tools by responding with JSON only.\n"
                        'Schema: {"tool": <name>, "arguments": {..}}\n'
                        'If no tool is needed, respond with {"tool": null}.\n\n'
                        f"Available tools:\n{tool_list}"
                    )
                ),
                HumanMessage(content=question),
            ]
            try:
                tool_call = llm.invoke(plan_prompt).content.strip()
            except Exception as e:  # noqa: BLE001
                if looks_like_rate_limit_error(e):
                    provider = getattr(settings, "llm_provider", "")
                    model = getattr(settings, "llm_model", "")
                    answer = (
                        "The configured LLM is currently rate-limited / out of quota, so I can't plan tool usage right now.\n\n"
                        "Fix options:\n"
                        f"- Wait and retry (provider={provider}, model={model})\n"
                        "- Switch to LM Studio (LLM_PROVIDER=lmstudio)\n"
                        "- Or set LLM_FALLBACK_PROVIDER / LLM_FALLBACK_MODEL for automatic fallback\n\n"
                        "If you want, you can still call a tool by sending JSON like:\n"
                        '{"tool": "fs_list", "arguments": {"path": "D:/AgenticRAG"}}'
                    )
                    return {
                        "messages": state["messages"]
                        + [AIMessage(content=f"{answer}\n\nSources: none")],
                        "sources": [],
                    }
                raise
            try:
                data = __import__("json").loads(tool_call)
            except Exception:
                data = {"tool": None}

            tool_name = data.get("tool")
            if not tool_name:
                try:
                    answer = llm.invoke(state["messages"]).content
                except Exception as e:  # noqa: BLE001
                    if looks_like_rate_limit_error(e):
                        provider = getattr(settings, "llm_provider", "")
                        model = getattr(settings, "llm_model", "")
                        answer = (
                            "The configured LLM is currently rate-limited / out of quota, so I can't answer right now.\n\n"
                            "Fix options:\n"
                            f"- Wait and retry (provider={provider}, model={model})\n"
                            "- Switch to LM Studio (LLM_PROVIDER=lmstudio)\n"
                            "- Or set LLM_FALLBACK_PROVIDER / LLM_FALLBACK_MODEL for automatic fallback"
                        )
                    else:
                        raise
                return {
                    "messages": state["messages"]
                    + [AIMessage(content=f"{answer}\n\nSources: none")],
                    "sources": [],
                }

            result = mcp.call_tool(str(tool_name), dict(data.get("arguments") or {}))
            answer_prompt = [
                SystemMessage(
                    content=(
                        "Answer the user. You used an external tool; incorporate its result. "
                        "If the result is large, summarize."
                    )
                ),
                SystemMessage(content=f"TOOL_RESULT:\n{result}"),
                *state["messages"],
            ]
            try:
                answer = llm.invoke(answer_prompt).content
            except Exception as e:  # noqa: BLE001
                if looks_like_rate_limit_error(e):
                    # Deterministic fallback: return the raw tool result rather than erroring.
                    rendered = str(result)
                    if len(rendered) > 4000:
                        rendered = rendered[:4000].rstrip() + "\n…(truncated)"
                    answer = (
                        "Tool executed successfully, but the LLM is currently rate-limited / out of quota so I can't summarize it.\n\n"
                        f"TOOL_RESULT:\n{rendered}"
                    )
                else:
                    raise
            return {
                "messages": state["messages"]
                + [AIMessage(content=f"{answer}\n\nSources: none")],
                "sources": [],
            }

    def direct_agent(state: AgentState) -> dict[str, Any]:
        try:
            answer = llm.invoke(
                [
                    SystemMessage(
                        content=(
                            "You are a helpful assistant. Use the user's profile if relevant."
                        )
                    ),
                    SystemMessage(content=f"PROFILE: {state.get('profile', {})}"),
                    *state["messages"],
                ]
            ).content
        except Exception as e:  # noqa: BLE001
            if looks_like_rate_limit_error(e):
                provider = getattr(settings, "llm_provider", "")
                model = getattr(settings, "llm_model", "")
                answer = (
                    "The configured LLM is currently rate-limited / out of quota, so I can't answer right now.\n\n"
                    "Fix options:\n"
                    f"- Wait and retry (provider={provider}, model={model})\n"
                    "- Switch to LM Studio (LLM_PROVIDER=lmstudio)\n"
                    "- Or set LLM_FALLBACK_PROVIDER / LLM_FALLBACK_MODEL for automatic fallback"
                )
            else:
                raise
        return {
            "messages": state["messages"]
            + [AIMessage(content=f"{answer}\n\nSources: none")],
            "sources": [],
        }

    graph = StateGraph(AgentState)
    graph.add_node("supervisor", supervisor)
    graph.add_node("rag_agent", rag_agent)
    graph.add_node("tool_agent", tool_agent)
    graph.add_node("direct_agent", direct_agent)

    def route_edge(state: dict[str, Any]) -> str:
        return state["route"]

    graph.set_entry_point("supervisor")
    graph.add_conditional_edges(
        "supervisor",
        route_edge,
        {
            "rag": "rag_agent",
            "tool": "tool_agent",
            "direct": "direct_agent",
        },
    )
    graph.add_edge("rag_agent", END)
    graph.add_edge("tool_agent", END)
    graph.add_edge("direct_agent", END)

    return graph.compile()
