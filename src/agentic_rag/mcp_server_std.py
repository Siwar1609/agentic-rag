from __future__ import annotations

import argparse
import os
import sys
from typing import Any

from mcp.server.fastmcp import FastMCP


mcp = FastMCP("agenticrag")


def _safe_norm(path: str) -> str:
    return os.path.abspath(os.path.normpath(path))


@mcp.tool()
def fs_list(path: str) -> dict[str, Any]:
    """List files under a directory."""
    path = _safe_norm(path)
    if not os.path.isdir(path):
        raise ValueError(f"Not a directory: {path}")
    items = []
    for name in os.listdir(path):
        full = os.path.join(path, name)
        items.append({"name": name, "is_dir": os.path.isdir(full)})
    items = sorted(items, key=lambda x: (not x["is_dir"], x["name"]))
    return {"path": path, "items": items}


@mcp.tool()
def fs_read_text(path: str, max_bytes: int = 200_000) -> dict[str, Any]:
    """Read a UTF-8 text file."""
    path = _safe_norm(path)
    if not os.path.isfile(path):
        raise ValueError(f"Not a file: {path}")
    with open(path, "rb") as f:
        data = f.read(max_bytes)
    return {"path": path, "text": data.decode("utf-8", errors="replace")}


@mcp.tool()
def fs_search_text(root: str, query: str, limit: int = 20) -> dict[str, Any]:
    """Search for a substring in text files under a directory."""
    root = _safe_norm(root)
    if not os.path.isdir(root):
        raise ValueError(f"Not a directory: {root}")

    matches: list[dict[str, Any]] = []
    q = query.lower()
    for base, _, files in os.walk(root):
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
                matches.append({"path": _safe_norm(path)})
                if len(matches) >= limit:
                    return {"query": query, "matches": matches}
    return {"query": query, "matches": matches}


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

    try:
        mcp.run()
    except KeyboardInterrupt:
        # Clean exit when the user stops the server manually.
        return


if __name__ == "__main__":
    main()
