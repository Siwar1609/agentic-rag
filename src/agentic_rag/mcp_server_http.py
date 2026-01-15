from __future__ import annotations

import argparse
import sys

import uvicorn
from mcp.server.fastmcp import FastMCP
from starlette.routing import Route

from .mcp_tools import register_tools
from .runtime import get_runtime, preload_runtime


mcp = FastMCP("agenticrag")
register_tools(mcp)


def build_streamable_http_app():
    """Create an ASGI app that serves MCP over Streamable HTTP.

    Notes:
    - The returned app already exposes the MCP endpoint at `/mcp`.
      Do not mount it under `/mcp` again, or clients will hit `/mcp/mcp`.
    - Some MCP clients normalize URLs and may add a trailing slash.
      We add `/mcp/` as an alias.
    """

    app = mcp.streamable_http_app()

    try:
        routes = getattr(app, "routes", None) or []
        for r in list(routes):
            if getattr(r, "path", None) == "/mcp" and hasattr(r, "endpoint"):
                routes.append(
                    Route(
                        "/mcp/",
                        endpoint=r.endpoint,
                        methods=getattr(r, "methods", None),
                        name=getattr(r, "name", None),
                    )
                )
                break
    except Exception:  # noqa: BLE001
        pass

    return app


# Default app for the standalone MCP HTTP server entrypoint.
app = build_streamable_http_app()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="agenticrag-mcp-http",
        description=(
            "AgenticRAG MCP server over Streamable HTTP. "
            "Use in MCP clients via a URL (instead of a command)."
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
        "--preload",
        action="store_true",
        help="(Deprecated; warmup runs by default)",
    )
    parser.add_argument(
        "--preload-embeddings",
        action="store_true",
        help="(Deprecated; embeddings warmup runs by default)",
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
        f"[agenticrag] MCP HTTP server: http://{args.host}:{args.port}/mcp\n"
    )

    uvicorn.run(
        "agentic_rag.mcp_server_http:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )


if __name__ == "__main__":
    main()
