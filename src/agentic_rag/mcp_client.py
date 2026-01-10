from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from typing import Any


@dataclass
class McpTool:
    name: str
    description: str


class McpClient:
    """Very small stdio client matching our minimal MCP-like server."""

    def __init__(self, command: str, args: list[str]):
        if not command:
            raise RuntimeError(
                "MCP_SERVER_COMMAND is not configured. Set it in .env (see .env.example)."
            )
        self.command = command
        self.args = args
        self._proc: subprocess.Popen[str] | None = None
        self._next_id = 1

    def __enter__(self) -> "McpClient":
        self._proc = subprocess.Popen(
            [self.command, *self.args],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return self

    def __exit__(self, exc_type, exc, tb) -> None:  # noqa: ANN001
        if self._proc is not None:
            try:
                self._proc.kill()
            except Exception:  # noqa: BLE001
                pass

    def _rpc(self, method: str, params: dict[str, Any] | None = None) -> Any:
        if self._proc is None or self._proc.stdin is None or self._proc.stdout is None:
            raise RuntimeError("MCP client not started")

        req_id = self._next_id
        self._next_id += 1
        req = {"id": req_id, "method": method}
        if params is not None:
            req["params"] = params
        self._proc.stdin.write(json.dumps(req) + "\n")
        self._proc.stdin.flush()

        line = self._proc.stdout.readline()
        if not line:
            raise RuntimeError("MCP server closed")
        resp = json.loads(line)
        if resp.get("error"):
            raise RuntimeError(resp["error"].get("message", "MCP error"))
        return resp.get("result")

    def list_tools(self) -> list[McpTool]:
        result = self._rpc("tools/list")
        tools = result.get("tools", [])
        return [McpTool(name=t["name"], description=t.get("description", "")) for t in tools]

    def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        return self._rpc("tools/call", params={"name": name, "arguments": arguments})
