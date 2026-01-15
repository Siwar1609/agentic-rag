from __future__ import annotations
from fastapi import UploadFile, File
import os
import shutil
from pathlib import Path
import argparse
import os
import sys
from contextlib import asynccontextmanager
from typing import Any
import re
import time

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from langchain_core.messages import HumanMessage

from .embeddings import HashEmbeddings
from .llm import looks_like_rate_limit_error
from .path_utils import safe_abs_native, safe_abs_standard
from .rag import ingest_docs, ingest_paths
from .runtime import ensure_session_id, get_runtime, preload_runtime
from fastapi.middleware.cors import CORSMiddleware

def _env_flag(name: str, default: bool) -> bool:
    v = os.getenv(name)
    if v is None:
        return default
    return v.strip().lower() in {"1", "true", "yes", "y", "on"}


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Preload models once at startup so the first request is fast and
    # misconfiguration fails early.
    # NOTE: Model warmup is performed only by the launcher.
    # These env flags remain for power users, but default to off.
    preload_llm = _env_flag("AGENTICRAG_PRELOAD_LLM", False)
    preload_embeddings = _env_flag("AGENTICRAG_PRELOAD_EMBEDDINGS", False)

    if preload_llm or preload_embeddings:
        try:
            preload_runtime(
                preload_llm=preload_llm, preload_embeddings=preload_embeddings
            )
        except Exception as e:  # noqa: BLE001
            # Keep the server running, but surface a clear startup error.
            sys.stderr.write(f"[agenticrag] Startup preload failed: {e}\n")
    yield


app = FastAPI(
    title="AgenticRAG Tools API",
    description="REST API for AgenticRAG tools (filesystem, ingest, agentic RAG)",
    version="0.1.0",
    lifespan=lifespan,
)

origins = [
    "http://localhost:3000",  #  frontend
    "http://127.0.0.1:3000",
  
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, OPTIONS...
    allow_headers=["*"],
)
def _safe_norm(path: str) -> str:
    """Normalize and make path absolute (standard forward-slash format)."""
    return safe_abs_standard(path)


# Request/Response models
class FsListRequest(BaseModel):
    path: str = Field(..., description="Directory path to list")


class FsListItem(BaseModel):
    name: str
    is_dir: bool


class FsListResponse(BaseModel):
    path: str
    items: list[FsListItem]


class FsReadTextRequest(BaseModel):
    path: str = Field(..., description="File path to read")
    max_bytes: int = Field(200_000, description="Maximum bytes to read", ge=1)


class FsReadTextResponse(BaseModel):
    path: str
    text: str


class FsSearchTextRequest(BaseModel):
    root: str = Field(..., description="Root directory to search in")
    query: str = Field(..., description="Text to search for")
    limit: int = Field(20, description="Maximum number of matches", ge=1, le=100)


class FsSearchMatch(BaseModel):
    path: str


class FsSearchTextResponse(BaseModel):
    query: str
    matches: list[FsSearchMatch]


class ApiInfoResponse(BaseModel):
    name: str
    version: str
    endpoints: dict[str, str]


class ChatRequest(BaseModel):
    message: str = Field(..., description="User message")
    session_id: str | None = Field(None, description="Optional session id (for memory)")


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    sources: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Sources used to answer (docs-first). Items include id/source/locations.",
    )
    sources_text: str = Field(
        default="Sources: none",
        description="Human-readable sources block appended to the answer.",
    )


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
    """Ensure the returned answer ends with exactly one Sources block."""

    base = (answer or "").rstrip()
    base = _SOURCES_TAIL_RE.sub("", base).rstrip()
    return f"{base}\n\n{sources_text}" if base else sources_text


class DocsIngestRequest(BaseModel):
    mode: str | None = Field(
        default=None,
        description=(
            "Optional ingest mode. Use 'hash' to ingest offline without any embeddings server. "
            "Default is auto (use configured EMBEDDINGS_PROVIDER)."
        ),
    )
    path: str | None = Field(
        default=None,
        description=(
            "File or directory to ingest. If a file, ingests only that file. "
            "If a directory, ingests all supported files under it."
        ),
    )
    paths: list[str] | None = Field(
        default=None,
        description=(
            "Multiple file/directory paths to ingest. Each path may be a file or a directory."
        ),
    )
    # Back-compat (treated as a single ingest path)
    docs_dir: str | None = Field(default=None, description="Override Settings.docs_dir")
    chroma_dir: str | None = Field(
        default=None, description="Override Settings.chroma_dir"
    )


def _friendly_embeddings_http_error(e: Exception) -> tuple[int, dict[str, Any]]:
    msg = str(e)
    low = msg.lower()

    if "no models loaded" in low:
        return (
            400,
            {
                "error": "Embeddings server reports: No models loaded",
                "how_to_fix": [
                    "LM Studio: open Developer tab and load an *embedding* model.",
                    "Set EMBEDDINGS_MODEL to the embedding model name (from GET /v1/models).",
                    "Or set EMBEDDINGS_PROVIDER=hash to ingest offline (lower quality).",
                ],
                "detail": msg,
            },
        )

    if "winerror 10061" in low or "connection refused" in low:
        return (
            400,
            {
                "error": "Embeddings server connection refused",
                "how_to_fix": [
                    "Start LM Studio server (or your OpenAI-compatible endpoint).",
                    "Verify OPENAI_BASE_URL points to the running server (e.g. http://localhost:1234/v1).",
                    "Or set EMBEDDINGS_PROVIDER=hash to ingest offline.",
                ],
                "detail": msg,
            },
        )

    if "embeddings_model is not set" in low or "embeddings_model" in low:
        return (
            400,
            {
                "error": "Embeddings model is not configured",
                "how_to_fix": [
                    "Set EMBEDDINGS_MODEL in your .env.",
                    "For LM Studio: load an embedding model and copy its name from GET /v1/models.",
                ],
                "detail": msg,
            },
        )

    return (500, {"error": "Ingest failed", "detail": msg})


# Tool implementations
def fs_list(path: str) -> dict[str, Any]:
    """List files under a directory."""
    native = safe_abs_native(path)
    if not os.path.isdir(native):
        raise ValueError(f"Not a directory: {path}")
    items = []
    for name in os.listdir(native):
        full = os.path.join(native, name)
        items.append({"name": name, "is_dir": os.path.isdir(full)})
    items = sorted(items, key=lambda x: (not x["is_dir"], x["name"]))
    return {"path": safe_abs_standard(native), "items": items}


def fs_read_text(path: str, max_bytes: int = 200_000) -> dict[str, Any]:
    """Read a UTF-8 text file."""
    native = safe_abs_native(path)
    if not os.path.isfile(native):
        raise ValueError(f"Not a file: {path}")
    with open(native, "rb") as f:
        data = f.read(max_bytes)
    return {
        "path": safe_abs_standard(native),
        "text": data.decode("utf-8", errors="replace"),
    }


def fs_search_text(root: str, query: str, limit: int = 20) -> dict[str, Any]:
    """Search for a substring in text files under a directory."""
    native_root = safe_abs_native(root)
    if not os.path.isdir(native_root):
        raise ValueError(f"Not a directory: {root}")

    matches: list[dict[str, Any]] = []
    q = query.lower()
    for base, _, files in os.walk(native_root):
        for name in files:
            low = name.lower()
            if not (low.endswith(".txt") or low.endswith(".md") or low.endswith(".py")):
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


# REST API endpoints
@app.get("/", response_model=ApiInfoResponse)
def root() -> dict[str, Any]:
    """Root endpoint with API information."""
    return {
        "name": "AgenticRAG Tools API",
        "version": "0.1.0",
        "endpoints": {
            "list_directory": "POST /fs/list",
            "read_file": "POST /fs/read",
            "search_text": "POST /fs/search",
            "ingest_docs": "POST /docs/ingest",
            "ingest_docs_path": "POST /docs/ingest-path",
            "chat": "POST /chat",
        },
    }


@app.post("/docs/ingest")
def api_docs_ingest(request: DocsIngestRequest | None = None) -> dict[str, Any]:
    """Ingest documents from Settings.docs_dir into the Chroma vector store."""
    runtime = get_runtime()
    try:
        req = request or DocsIngestRequest()
        chroma_dir = req.chroma_dir or runtime.settings.chroma_dir
        chroma_dir_native = safe_abs_native(chroma_dir)

        if req.paths:
            ingest_targets = req.paths
        elif req.path:
            ingest_targets = [req.path]
        elif req.docs_dir:
            ingest_targets = [req.docs_dir]
        else:
            ingest_targets = [runtime.settings.docs_dir]

        if (req.mode or "").strip().lower() == "hash":
            embeddings = HashEmbeddings()
        else:
            embeddings = runtime.get_embeddings()
            # Preflight so we fail fast with a clear message.
            embeddings.embed_query("embeddings_preflight")

        # Prefer the multi-path ingest when user provides explicit targets.
        if len(ingest_targets) == 1:
            count = ingest_docs(
                docs_dir=ingest_targets[0],
                chroma_dir=chroma_dir_native,
                embeddings=embeddings,
            )
        else:
            count = ingest_paths(
                paths=ingest_targets,
                chroma_dir=chroma_dir_native,
                embeddings=embeddings,
            )
        return {
            "paths": [_safe_norm(p) for p in ingest_targets],
            "chroma_dir": safe_abs_standard(chroma_dir_native),
            "chunks": count,
        }
    except Exception as e:  # noqa: BLE001
        status, payload = _friendly_embeddings_http_error(e)
        raise HTTPException(status_code=status, detail=payload) from e
@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)

    filename = f"{int(time.time())}_{file.filename}"
    file_path = upload_dir / filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "filename": file.filename,
        "file_path": str(file_path.resolve()),
        "content_type": file.content_type,
        "size": file_path.stat().st_size
    }
@app.post("/docs/ingest-path")
def api_docs_ingest_path(request: DocsIngestRequest) -> dict[str, Any]:
    """Ingest documents from explicit file/folder paths."""
    if not (request.path or request.paths or request.docs_dir):
        raise HTTPException(
            status_code=400,
            detail="Provide at least one of: path, paths, docs_dir",
        )
    return api_docs_ingest(request)



@app.post("/chat", response_model=ChatResponse)
def api_chat(request: ChatRequest) -> dict[str, Any]:
    """Agentic chat: automatically routes between RAG/tool/direct based on the user request."""
    runtime = get_runtime()

    session_id = ensure_session_id(request.session_id)
    user_text = (request.message or "").strip()
    if not user_text:
        raise HTTPException(status_code=400, detail="message is required")

    runtime.memory.append_turn(session_id, "user", user_text)
    recent = runtime.memory.get_recent_turns(session_id, limit=20)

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
        "session_id": session_id,
        "profile": runtime.memory.get_profile(),
    }

    try:
        out = runtime.graph.invoke(state)
        ai_msg = out["messages"][-1].content
        sources = out.get("sources") or []
        sources_text = _format_sources_text(sources)

        answer = _normalize_answer_with_sources(str(ai_msg), sources_text)

        # Store the assistant turn without the appended sources block to keep memory compact.
        runtime.memory.append_turn(
            session_id,
            "assistant",
            _SOURCES_TAIL_RE.sub("", str(ai_msg)).rstrip(),
        )
        return {
            "session_id": session_id,
            "answer": answer,
            "sources": sources,
            "sources_text": sources_text,
        }
    except Exception as e:  # noqa: BLE001
        if looks_like_rate_limit_error(e):
            provider = getattr(runtime.settings, "llm_provider", "")
            model = getattr(runtime.settings, "llm_model", "")
            raise HTTPException(
                status_code=429,
                detail={
                    "error": "LLM quota/rate-limit exceeded",
                    "provider": provider,
                    "model": model,
                    "how_to_fix": [
                        "Wait and retry.",
                        "Or switch providers (e.g. set LLM_PROVIDER=lmstudio).",
                        "Or configure automatic fallback via LLM_FALLBACK_PROVIDER / LLM_FALLBACK_MODEL.",
                    ],
                    "detail": str(e),
                },
            ) from e
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/fs/list", response_model=FsListResponse)
def api_fs_list(request: FsListRequest) -> dict[str, Any]:
    """List files and directories under a given path."""
    try:
        return fs_list(request.path)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except OSError as e:
        raise HTTPException(status_code=500, detail=f"OS error: {e}") from e


@app.post("/fs/read", response_model=FsReadTextResponse)
def api_fs_read_text(request: FsReadTextRequest) -> dict[str, Any]:
    """Read the contents of a text file."""
    try:
        return fs_read_text(request.path, request.max_bytes)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except OSError as e:
        raise HTTPException(status_code=500, detail=f"OS error: {e}") from e


@app.post("/fs/search", response_model=FsSearchTextResponse)
def api_fs_search_text(request: FsSearchTextRequest) -> dict[str, Any]:
    """Search for text in files under a directory."""
    try:
        return fs_search_text(request.root, request.query, request.limit)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except OSError as e:
        raise HTTPException(status_code=500, detail=f"OS error: {e}") from e


def main(argv: list[str] | None = None) -> None:
    """Run the FastAPI server."""
    parser = argparse.ArgumentParser(
        prog="agenticrag-api",
        description="AgenticRAG REST API server using FastAPI",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host to bind to (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind to (default: 8000)",
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development",
    )
    parser.add_argument(
        "--no-preload",
        action="store_true",
        help="(No-op) Warmup is handled by the launcher.",
    )
    parser.add_argument(
        "--preload-embeddings",
        action="store_true",
        help="(No-op) Warmup is handled by the launcher.",
    )
    parser.add_argument(
        "--no-preload-embeddings",
        action="store_true",
        help="(No-op) Warmup is handled by the launcher.",
    )
    args = parser.parse_args(argv)

    # Keep lifespan preload disabled unless explicitly enabled via env.
    os.environ.setdefault("AGENTICRAG_PRELOAD_LLM", "0")
    os.environ.setdefault("AGENTICRAG_PRELOAD_EMBEDDINGS", "0")

    sys.stderr.write(
        f"[agenticrag] Starting FastAPI server on http://{args.host}:{args.port}\n"
        f"[agenticrag] API docs available at http://{args.host}:{args.port}/docs\n"
    )

    uvicorn.run(
        "agentic_rag.fastapi_server:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )


if __name__ == "__main__":
    main()
