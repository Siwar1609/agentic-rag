from __future__ import annotations

import re
from typing import Any

from langchain_core.messages import HumanMessage
from mcp.server.fastmcp import FastMCP

from .path_utils import safe_abs_native, safe_abs_standard
from .rag import ingest_docs, ingest_paths
from .runtime import ensure_session_id, get_runtime


def _format_sources_text(sources: list[dict[str, Any]] | None) -> str:
    if not sources:
        return "Sources: none"
    lines: list[str] = ["Sources:"]
    for s in sources:
        sid = s.get("id")
        src = s.get("source") or s.get("raw_source") or "unknown"
        locs = s.get("locations") or []
        loc_suffix = f" ({'; '.join(locs)})" if locs else ""
        prefix = f"- [{sid}] " if sid is not None else "- "
        lines.append(f"{prefix}{src}{loc_suffix}")
    return "\n".join(lines)


_SOURCES_TAIL_RE = re.compile(r"\n+Sources:\s*(?:.|\n)*\Z", flags=re.IGNORECASE)


def _normalize_answer_with_sources(answer: str, sources_text: str) -> str:
    base = (answer or "").rstrip()
    base = _SOURCES_TAIL_RE.sub("", base).rstrip()
    return f"{base}\n\n{sources_text}" if base else sources_text


def register_tools(mcp: FastMCP) -> None:
    """Register AgenticRAG tools on a FastMCP instance.

    This keeps tool definitions consistent across stdio and HTTP transports.
    """

    @mcp.tool()
    def fs_list(path: str) -> dict[str, Any]:
        """List files under a directory."""
        import os

        path_native = safe_abs_native(path)
        if not os.path.isdir(path_native):
            raise ValueError(f"Not a directory: {safe_abs_standard(path)}")
        items = []
        for name in os.listdir(path_native):
            full = os.path.join(path_native, name)
            items.append({"name": name, "is_dir": os.path.isdir(full)})
        items = sorted(items, key=lambda x: (not x["is_dir"], x["name"]))
        return {"path": safe_abs_standard(path_native), "items": items}

    @mcp.tool()
    def fs_read_text(path: str, max_bytes: int = 200_000) -> dict[str, Any]:
        """Read a UTF-8 text file."""
        import os

        path_native = safe_abs_native(path)
        if not os.path.isfile(path_native):
            raise ValueError(f"Not a file: {safe_abs_standard(path)}")
        with open(path_native, "rb") as f:
            data = f.read(max_bytes)
        return {
            "path": safe_abs_standard(path_native),
            "text": data.decode("utf-8", errors="replace"),
        }

    @mcp.tool()
    def fs_search_text(root: str, query: str, limit: int = 20) -> dict[str, Any]:
        """Search for a substring in text files under a directory."""
        import os

        root_native = safe_abs_native(root)
        if not os.path.isdir(root_native):
            raise ValueError(f"Not a directory: {safe_abs_standard(root)}")

        matches: list[dict[str, Any]] = []
        q = query.lower()
        for base, _, files in os.walk(root_native):
            for name in files:
                low = name.lower()
                if not (
                    low.endswith(".txt") or low.endswith(".md") or low.endswith(".py")
                ):
                    continue
                path = os.path.join(base, name)
                try:
                    with open(path, "r", encoding="utf-8", errors="ignore") as f:
                        text = f.read()
                except OSError:
                    continue
                if q in text.lower():
                    matches.append({"path": safe_abs_standard(path)})
                    if len(matches) >= limit:
                        return {"query": query, "matches": matches}
        return {"query": query, "matches": matches}

    @mcp.tool()
    def docs_ingest() -> dict[str, Any]:
        """Ingest documents from Settings.docs_dir into the Chroma vector store."""
        runtime = get_runtime()

        embeddings = runtime.get_embeddings()
        try:
            embeddings.embed_query("embeddings_preflight")
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            if "no models loaded" in msg.lower():
                raise ValueError(
                    "Embeddings server reports: No models loaded. "
                    "LM Studio: load an embedding model in the Developer tab (or use `lms load`). "
                    "Then set EMBEDDINGS_MODEL, or set EMBEDDINGS_PROVIDER=hash for offline ingest."
                ) from e
            raise

        count = ingest_docs(
            docs_dir=runtime.settings.docs_dir,
            chroma_dir=runtime.settings.chroma_dir,
            embeddings=embeddings,
        )
        return {
            "docs_dir": safe_abs_standard(runtime.settings.docs_dir),
            "chroma_dir": safe_abs_standard(runtime.settings.chroma_dir),
            "chunks": count,
        }

    @mcp.tool()
    def docs_ingest_path(
        path: str | None = None,
        paths: list[str] | None = None,
        chroma_dir: str | None = None,
        mode: str | None = None,
    ) -> dict[str, Any]:
        """Ingest docs from explicit file/folder path(s).

        Rules:
        - If a provided path is a file: ingest just that file.
        - If a provided path is a directory: ingest all supported files under it.
        """

        runtime = get_runtime()

        ingest_targets: list[str]
        if paths:
            ingest_targets = paths
        elif path:
            ingest_targets = [path]
        else:
            raise ValueError("Provide `path` or `paths`")

        target_chroma_dir = chroma_dir or runtime.settings.chroma_dir

        if (mode or "").strip().lower() == "hash":
            from .embeddings import HashEmbeddings

            embeddings = HashEmbeddings()
        else:
            embeddings = runtime.get_embeddings()
            try:
                embeddings.embed_query("embeddings_preflight")
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                if "no models loaded" in msg.lower():
                    raise ValueError(
                        "Embeddings server reports: No models loaded. "
                        "LM Studio: load an embedding model in the Developer tab (or use `lms load`). "
                        "Then set EMBEDDINGS_MODEL, or set mode='hash' for offline ingest."
                    ) from e
                raise

        count = ingest_paths(
            paths=ingest_targets,
            chroma_dir=target_chroma_dir,
            embeddings=embeddings,
        )
        return {
            "paths": [safe_abs_standard(p) for p in ingest_targets],
            "chroma_dir": safe_abs_standard(target_chroma_dir),
            "chunks": count,
        }

    @mcp.tool()
    def chat(message: str, session_id: str | None = None) -> dict[str, Any]:
        """Agentic chat: routes between RAG/tool/direct based on the user request."""
        runtime = get_runtime()
        sid = ensure_session_id(session_id)
        text = (message or "").strip()
        if not text:
            raise ValueError("message is required")

        runtime.memory.append_turn(sid, "user", text)
        recent = runtime.memory.get_recent_turns(sid, limit=20)

        messages: list[Any] = []
        for t in recent:
            if t.role == "user":
                messages.append(HumanMessage(content=t.content))
            else:
                messages.append({"type": "ai", "content": t.content})

        normalized: list[Any] = []
        for m in messages:
            if isinstance(m, HumanMessage):
                normalized.append(m)
            else:
                normalized.append(
                    __import__("langchain_core.messages").messages.AIMessage(
                        content=m["content"]
                    )
                )

        state = {
            "messages": normalized,
            "session_id": sid,
            "profile": runtime.memory.get_profile(),
        }
        out = runtime.graph.invoke(state)
        ai_msg = out["messages"][-1].content
        sources = out.get("sources") or []
        sources_text = _format_sources_text(sources)

        # Always return a single normalized Sources block at the bottom.
        answer = _normalize_answer_with_sources(str(ai_msg), sources_text)

        # Store without sources tail for compact memory.
        runtime.memory.append_turn(
            sid, "assistant", _SOURCES_TAIL_RE.sub("", str(ai_msg)).rstrip()
        )
        return {
            "session_id": sid,
            "answer": answer,
            "sources": sources,
            "sources_text": sources_text,
        }
