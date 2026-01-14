from __future__ import annotations

import os
from typing import Any, Literal, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph

from .embeddings import build_embeddings
from .llm import build_llm
from .mcp_client import McpClient
from .rag import build_vectorstore


class AgentState(TypedDict):
    messages: list[BaseMessage]
    session_id: str
    profile: dict[str, str]


Route = Literal["rag", "tool", "direct"]


def build_graph(
    settings, llm: Any | None = None
) -> Any:  # settings is Settings, but keep import-light
    llm = llm or build_llm(settings)

    def _get_retriever():
        embeddings = build_embeddings(settings)
        vs = build_vectorstore(chroma_dir=settings.chroma_dir, embeddings=embeddings)
        return vs.as_retriever(search_kwargs={"k": 5})

    def supervisor(state: AgentState) -> dict[str, Any]:
        """Route the user request to RAG, MCP tools, or direct answer."""
        user_msg = next(
            (m for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            None,
        )
        question = user_msg.content if user_msg else ""

        prompt = [
            SystemMessage(
                content=(
                    "You are a supervisor that routes user requests. "
                    "Return exactly one token: rag, tool, or direct.\n\n"
                    "Default to rag (docs-first).\n"
                    "Choose tool when you need to read/list/search files.\n"
                    "Choose direct only for greetings, chit-chat, or purely general knowledge that does not need local docs.\n"
                    "Choose tool when you need to read/list/search files.\n"
                    "If unsure between rag and direct, choose rag."
                )
            ),
            HumanMessage(content=question),
        ]
        route_text = llm.invoke(prompt).content.strip().lower()
        # Docs-first by default.
        route: Route = "rag"
        if "tool" in route_text:
            route = "tool"
        elif "direct" in route_text:
            route = "direct"
        return {"route": route}

    def rag_agent(state: AgentState) -> dict[str, Any]:
        user_msg = next(
            (m for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            None,
        )
        question = user_msg.content if user_msg else ""

        try:
            retriever = _get_retriever()
            # LangChain retrievers are runnables in newer versions.
            if hasattr(retriever, "invoke"):
                docs = retriever.invoke(question)
            else:
                docs = retriever.get_relevant_documents(question)
        except Exception as e:  # noqa: BLE001
            # Common when embeddings aren't configured or no embedding model is loaded (LM Studio).
            prompt = [
                SystemMessage(
                    content=(
                        "RAG retrieval is unavailable. Answer without document lookup. "
                        "Also tell the user how to enable RAG (configure embeddings / load an embedding model)."
                    )
                ),
                SystemMessage(
                    content=(
                        f"RAG_ERROR: {e}\n"
                        "To enable RAG, set EMBEDDINGS_PROVIDER/EMBEDDINGS_MODEL in .env. "
                        "For LM Studio, load an embedding model and pick its name from GET /v1/models."
                    )
                ),
                *state["messages"],
            ]
            answer = llm.invoke(prompt).content
            return {
                "messages": state["messages"]
                + [AIMessage(content=f"{answer}\n\nSources : none")]
            }

        if not docs:
            answer = llm.invoke(state["messages"]).content
            return {
                "messages": state["messages"]
                + [AIMessage(content=f"{answer}\n\nSources : none")]
            }

        sources: list[str] = []
        for d in docs:
            src = d.metadata.get("source") if hasattr(d, "metadata") else None
            if not src:
                continue
            sources.append(os.path.basename(str(src)))
        # Deduplicate while keeping order.
        seen: set[str] = set()
        sources = [s for s in sources if not (s in seen or seen.add(s))]
        context = "\n\n".join(
            [
                f"SOURCE: {d.metadata.get('source','unknown')}\n{d.page_content}"
                for d in docs
            ]
        )

        prompt = [
            SystemMessage(
                content=(
                    "You answer using the provided context. If context is insufficient, say so and suggest what to add."
                )
            ),
            SystemMessage(content=f"CONTEXT:\n{context}"),
            *state["messages"],
        ]
        answer = llm.invoke(prompt).content
        return {
            "messages": state["messages"]
            + [
                AIMessage(
                    content=f"{answer}\n\nSources : {', '.join(sources) if sources else 'none'}"
                )
            ]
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
            tool_call = llm.invoke(plan_prompt).content.strip()
            try:
                data = __import__("json").loads(tool_call)
            except Exception:
                data = {"tool": None}

            tool_name = data.get("tool")
            if not tool_name:
                answer = llm.invoke(state["messages"]).content
                return {
                    "messages": state["messages"]
                    + [AIMessage(content=f"{answer}\n\nSources : none")]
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
            answer = llm.invoke(answer_prompt).content
            return {
                "messages": state["messages"]
                + [AIMessage(content=f"{answer}\n\nSources : none")]
            }

    def direct_agent(state: AgentState) -> dict[str, Any]:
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
        return {
            "messages": state["messages"]
            + [AIMessage(content=f"{answer}\n\nSources : none")]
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
