from __future__ import annotations

import argparse
import sys

import uvicorn
from fastapi import FastAPI

from .mcp_server_http import build_streamable_http_app
from .runtime import preload_runtime


def build_app() -> FastAPI:
    """Combined HTTP server.

    - MCP Streamable HTTP is served at `/mcp` (from FastMCP's streamable app).
    - The REST API is served at `/api/*` (mounts the existing FastAPI app).

    This keeps both protocols available under a single `uvicorn` process.
    """

    from .fastapi_server import app as rest_app

    # IMPORTANT: FastMCP's Streamable HTTP transport relies on lifespan startup
    # to initialize its internal task group. Starlette/FastAPI does NOT
    # automatically run lifespan events for mounted sub-apps, so mounting the MCP
    # app under a parent FastAPI causes `/mcp` to 500 with:
    #   "Task group is not initialized. Make sure to use run()."
    #
    # Fix: make the MCP app the root ASGI app (so its lifespan runs), and mount
    # the REST API under `/api`.
    mcp_app = build_streamable_http_app()
    mcp_app.mount("/api", rest_app)

    # Compatibility/ergonomics: also expose REST endpoints at the root so callers
    # can hit `/chat` directly when running the combined server.
    # `/mcp` continues to work because it is defined on the root app.
    mcp_app.mount("/", rest_app)
    return mcp_app


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="agenticrag-http",
        description=(
            "Combined HTTP server: MCP at /mcp and REST API at / (and /api). "
            "Useful when you want a single URL for clients."
        ),
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--reload", action="store_true")

    parser.add_argument(
        "--no-preload",
        action="store_true",
        help="Skip startup warmup (LLM + embeddings).",
    )
    parser.add_argument(
        "--no-preload-embeddings",
        action="store_true",
        help="Skip embeddings preflight at startup.",
    )
    args = parser.parse_args(argv)

    # NOTE: Model warmup is performed only by the launcher. This server does not
    # preload on its own to avoid unexpected model loading during requests.

    sys.stderr.write(
        f"[agenticrag] Combined HTTP server:\n"
        f"  MCP:  http://{args.host}:{args.port}/mcp\n"
        f"  REST: http://{args.host}:{args.port}/ (or /api)\n"
    )

    uvicorn.run(
        "agentic_rag.combined_http_server:build_app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        factory=True,
    )


if __name__ == "__main__":
    main()
