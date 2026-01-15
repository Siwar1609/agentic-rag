from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from rich.console import Console
from rich.prompt import IntPrompt, Prompt


def _in_venv() -> bool:
    return (hasattr(sys, "base_prefix") and sys.prefix != sys.base_prefix) or bool(
        os.getenv("VIRTUAL_ENV")
    )


def _project_root() -> Path:
    # src/agentic_rag/launcher.py -> repo root is 2 levels up from src
    return Path(__file__).resolve().parents[2]


def _venv_python(root: Path) -> Path | None:
    # Windows
    win = root / "venv" / "Scripts" / "python.exe"
    if win.exists():
        return win
    # Unix-ish
    nix = root / "venv" / "bin" / "python"
    if nix.exists():
        return nix
    return None


def _reexec_into_venv(console: Console) -> None:
    root = _project_root()
    py = _venv_python(root)
    if not py:
        console.print(
            "[red]No venv Python found.[/red] Expected `venv/Scripts/python.exe` (Windows) or `venv/bin/python`."
        )
        raise SystemExit(2)

    args = [str(py), "-m", "agentic_rag.launcher", *sys.argv[1:]]
    console.print(f"[dim]Re-launching with venv interpreter:[/dim] {py}")
    os.execv(str(py), args)


def _pick_mode(console: Console) -> str:
    console.print("\n[bold]Select what to start[/bold]")
    options = [
        ("cli", "Chat CLI"),
        ("mcp-stdio", "MCP server (stdio)"),
        ("mcp-http", "MCP server (HTTP /mcp)"),
        ("fastapi", "FastAPI REST server"),
        ("combined", "FastAPI + MCP (single HTTP server: /api + /mcp)"),
    ]

    for i, (_, label) in enumerate(options, start=1):
        console.print(f"  {i}. {label}")

    choice = IntPrompt.ask("Choice", default=1)
    if choice < 1 or choice > len(options):
        raise SystemExit("Invalid choice")
    return options[choice - 1][0]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="agenticrag-start",
        description=(
            "Interactive launcher for AgenticRAG. Re-execs into ./venv when available, "
            "optionally preloads runtime once, then starts the selected mode."
        ),
        add_help=True,
    )
    parser.add_argument(
        "--no-reexec",
        action="store_true",
        help="Do not re-exec into ./venv interpreter even if present.",
    )
    parser.add_argument(
        "--no-preload",
        action="store_true",
        help="Skip startup warmup prompts and warmup logic.",
    )
    args = parser.parse_args(argv)

    console = Console()

    if not args.no_reexec and not _in_venv():
        _reexec_into_venv(console)

    # Always initialize runtime during launcher startup so the first request
    # doesn't pay initialization cost (and to avoid "loading" surprises on
    # first chat() call).
    try:
        from .runtime import get_runtime

        with console.status("Initializing runtime…", spinner="dots"):
            _ = get_runtime()
    except Exception as e:  # noqa: BLE001
        console.print(f"[red]Runtime initialization failed:[/red] {e}")
        raise SystemExit(2)

    # Preload runtime once (so selected mode doesn't repeat warmup).
    preload = (
        "n"
        if args.no_preload
        else Prompt.ask("Preload models at startup?", choices=["y", "n"], default="y")
    )
    preload_embeddings = "n"
    if preload == "y" and not args.no_preload:
        preload_embeddings = Prompt.ask(
            "Preload embeddings too? (may eject chat model on single LM Studio port)",
            choices=["y", "n"],
            default="n",
        )

        from .runtime import preload_runtime

        try:
            preload_runtime(
                preload_llm=True,
                preload_embeddings=(preload_embeddings == "y"),
            )
        except Exception as e:  # noqa: BLE001
            console.print(f"[yellow]Startup preload failed (continuing):[/yellow] {e}")

    mode = _pick_mode(console)

    if mode == "cli":
        # Avoid double warmup: launcher already did it.
        from .cli import main as cli_main

        args2: list[str] = ["--no-preload"]
        if preload != "y" or preload_embeddings != "y":
            args2.append("--no-preload-embeddings")
        cli_main(args2)
        return

    if mode == "mcp-stdio":
        from .mcp_server_std import main as std_main

        std_main(["--no-preload"])
        return

    host = Prompt.ask("Host", default="127.0.0.1")
    port = IntPrompt.ask("Port", default=8765)

    if mode == "mcp-http":
        from .mcp_server_http import main as http_main

        args2 = ["--host", host, "--port", str(port), "--no-preload"]
        http_main(args2)
        return

    if mode == "fastapi":
        from .fastapi_server import main as api_main

        args2 = ["--host", host, "--port", str(port), "--no-preload"]
        api_main(args2)
        return

    if mode == "combined":
        from .combined_http_server import main as combined_main

        args2 = ["--host", host, "--port", str(port), "--no-preload"]
        combined_main(args2)
        return

    raise SystemExit(f"Unknown mode: {mode}")


if __name__ == "__main__":
    main()
