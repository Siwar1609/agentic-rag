from __future__ import annotations

import argparse
import sys

from mcp.server.fastmcp import FastMCP

from .mcp_tools import register_tools
from .runtime import preload_runtime


mcp = FastMCP("agenticrag")

register_tools(mcp)


def main(argv: list[str] | None = None) -> None:
    """Run the standards-based MCP server.

    This server uses stdio transport: an MCP client launches this process and
    communicates over stdin/stdout.
    """

    parser = argparse.ArgumentParser(
        prog="agenticrag-mcp-std",
        description=(
            "AgenticRAG standards-based MCP server (stdio). "
            "Use from an MCP-capable client by configuring command+args."
        ),
    )
    parser.add_argument(
        "--about",
        action="store_true",
        help="Print a short usage note and exit.",
    )
    parser.add_argument(
        "--no-preload",
        action="store_true",
        help="Skip LLM warmup at startup.",
    )
    emb_group = parser.add_mutually_exclusive_group()
    emb_group.add_argument(
        "--preload-embeddings",
        action="store_true",
        help="(Deprecated; embeddings are preloaded by default)",
    )
    emb_group.add_argument(
        "--no-preload-embeddings",
        action="store_true",
        help="Skip embeddings preflight at startup.",
    )
    args = parser.parse_args(argv)

    if args.about:
        sys.stdout.write(
            "This is a stdio MCP server. It does not listen on a TCP port.\n"
            "Configure your MCP client to launch it via:\n"
            "  python -m agentic_rag.mcp_server_std\n"
            "or (after install):\n"
            "  agenticrag-mcp-std\n"
        )
        return

    # When run manually in a terminal, this otherwise appears to "do nothing".
    # Print to stderr so MCP clients (which read stdout) aren’t affected.
    if sys.stdin.isatty() and sys.stdout.isatty():
        sys.stderr.write(
            "[agenticrag] MCP stdio server running (waiting for client on stdin/stdout)…\n"
        )

    # NOTE: Model warmup is performed only by the launcher. This server does not
    # preload on its own to avoid unexpected model loading during requests.

    try:
        mcp.run()
    except KeyboardInterrupt:
        # Clean exit when the user stops the server manually.
        return


if __name__ == "__main__":
    main()
