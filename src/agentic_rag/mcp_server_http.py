from __future__ import annotations

import argparse
import sys

import uvicorn
from mcp.server.fastmcp import FastMCP
from starlette.routing import Route

from .mcp_tools import register_tools
from .runtime import get_runtime


mcp = FastMCP("agenticrag")
register_tools(mcp)

# Create an ASGI app that serves MCP over Streamable HTTP.
# NOTE: The returned app already exposes the MCP endpoint at `/mcp`.
# Do not mount it under `/mcp` again, or clients will hit `/mcp/mcp`.
app = mcp.streamable_http_app()

# Some MCP clients normalize URLs and may add a trailing slash.
# The underlying Streamable HTTP app exposes `/mcp` (no slash), so we add `/mcp/` as an alias.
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
        "--preload",
        action="store_true",
        help="Warm up the LLM at startup (may fail if not configured).",
    )
    args = parser.parse_args(argv)

    # Preload is best-effort and optional; never block server start.
    if args.preload:
        try:
            get_runtime().preload()
        except Exception as e:  # noqa: BLE001
            sys.stderr.write(f"[agenticrag] Startup preload failed: {e}\n")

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
