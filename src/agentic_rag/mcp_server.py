from __future__ import annotations

# Minimal MCP-like stdio JSON-RPC server.
#
# This does NOT depend on an external MCP library (keeps setup simple).
# It implements a tiny subset needed for our demo: listing tools + calling tools.
#
# Protocol (very small, internal):
# - request: {"id": ..., "method": "tools/list"}
# - request: {"id": ..., "method": "tools/call", "params": {"name": str, "arguments": dict}}
# - response: {"id": ..., "result": ...} or {"id": ..., "error": {"message": str}}

import json
import os
import sys
from dataclasses import dataclass
from typing import Any

from .path_utils import safe_abs_native, safe_abs_standard


@dataclass(frozen=True)
class Tool:
    name: str
    description: str


TOOLS: list[Tool] = [
    Tool(
        name="fs_list",
        description="List files under a directory. args: {path: str}",
    ),
    Tool(
        name="fs_read_text",
        description="Read a UTF-8 text file. args: {path: str, max_bytes?: int}",
    ),
    Tool(
        name="fs_search_text",
        description="Search for a substring in text files under a directory. args: {root: str, query: str, limit?: int}",
    ),
]


def _safe_norm(path: str) -> str:
    return safe_abs_native(path)


def fs_list(path: str) -> dict[str, Any]:
    native = _safe_norm(path)
    if not os.path.isdir(native):
        raise ValueError(f"Not a directory: {safe_abs_standard(path)}")
    items = []
    for name in os.listdir(native):
        full = os.path.join(native, name)
        items.append({"name": name, "is_dir": os.path.isdir(full)})
    return {
        "path": safe_abs_standard(native),
        "items": sorted(items, key=lambda x: (not x["is_dir"], x["name"])),
    }


def fs_read_text(path: str, max_bytes: int = 200_000) -> dict[str, Any]:
    native = _safe_norm(path)
    if not os.path.isfile(native):
        raise ValueError(f"Not a file: {safe_abs_standard(path)}")
    with open(native, "rb") as f:
        data = f.read(max_bytes)
    return {
        "path": safe_abs_standard(native),
        "text": data.decode("utf-8", errors="replace"),
    }


def fs_search_text(root: str, query: str, limit: int = 20) -> dict[str, Any]:
    native_root = _safe_norm(root)
    if not os.path.isdir(native_root):
        raise ValueError(f"Not a directory: {safe_abs_standard(root)}")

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


def _tool_list() -> dict[str, Any]:
    return {"tools": [{"name": t.name, "description": t.description} for t in TOOLS]}


def _tool_call(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "fs_list":
        return fs_list(path=str(arguments.get("path", "")))
    if name == "fs_read_text":
        return fs_read_text(
            path=str(arguments.get("path", "")),
            max_bytes=int(arguments.get("max_bytes", 200_000)),
        )
    if name == "fs_search_text":
        return fs_search_text(
            root=str(arguments.get("root", "")),
            query=str(arguments.get("query", "")),
            limit=int(arguments.get("limit", 20)),
        )
    raise ValueError(f"Unknown tool: {name}")


def _respond(obj: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        # When testing manually in shells (especially PowerShell), it's easy to
        # accidentally send non-JSON lines. Ignore those instead of crashing.
        if not line.startswith("{"):
            continue
        try:
            req = json.loads(line)
            req_id = req.get("id")
            method = req.get("method")
            if method == "tools/list":
                _respond({"id": req_id, "result": _tool_list()})
                continue
            if method == "tools/call":
                params = req.get("params") or {}
                name = params.get("name")
                arguments = params.get("arguments") or {}
                result = _tool_call(str(name), dict(arguments))
                _respond({"id": req_id, "result": result})
                continue
            _respond({"id": req_id, "error": {"message": f"Unknown method: {method}"}})
        except Exception as e:  # noqa: BLE001
            _respond({"id": None, "error": {"message": str(e)}})


if __name__ == "__main__":
    main()
