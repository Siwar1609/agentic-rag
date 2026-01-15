from __future__ import annotations

import argparse
import os
from typing import Any

from rich.console import Console

from .config import Settings, load_settings
from .embeddings import build_embeddings
from .rag import ingest_paths


def _preflight_embeddings(
    console: Console, embeddings: Any, settings: Settings
) -> None:
    """Fail fast with a clear message if the embeddings endpoint is unreachable."""

    try:
        # Keep this tiny to avoid unnecessary cost/latency.
        embeddings.embed_query("embeddings_preflight")
    except Exception as e:  # noqa: BLE001
        # Heuristics: the most common failure in this repo is a localhost base URL with no server.
        msg = str(e)
        is_connection_refused = (
            "WinError 10061" in msg
            or "Connection refused" in msg
            or "APIConnectionError" in type(e).__name__
        )

        is_no_models_loaded = "No models loaded" in msg
        is_model_issue = "model" in msg.lower() and (
            "does not exist" in msg.lower()
            or "not found" in msg.lower()
            or "does not support" in msg.lower()
        )

        if is_connection_refused:
            console.print("[bold red]Embeddings connection error.[/bold red]")
            provider = (settings.embeddings_provider or "").strip() or "(unset)"
            model = (settings.embeddings_model or "").strip() or "(unset)"
            # For OpenAI-compatible servers, embeddings_base_url is the real target.
            target_url = (
                settings.embeddings_base_url
                if provider.lower() in {"lmstudio", "openai_compatible"}
                else "https://api.openai.com/v1"
            )
            console.print(
                "This usually means your OpenAI-compatible server (LM Studio / etc) is not running, "
                "or the configured embeddings base URL is pointing at a local port that isn't listening."
            )
            console.print(
                f"\nCurrent embeddings config: PROVIDER={provider} | MODEL={model} | BASE_URL={target_url}"
            )
            console.print("\nFix options:")
            console.print(
                "- If you want OpenAI: set `EMBEDDINGS_PROVIDER=openai` and ensure `OPENAI_API_KEY` is set."
            )
            console.print(
                "- If you want LM Studio/OpenAI-compatible: start the server and set "
                "`EMBEDDINGS_PROVIDER=lmstudio` (or `openai_compatible`), plus `EMBEDDINGS_BASE_URL` and `EMBEDDINGS_MODEL`."
            )
            console.print(
                "- If you just want to run locally (no network): set `EMBEDDINGS_PROVIDER=hash` (quality is limited)."
            )
            raise SystemExit(2)

        if is_no_models_loaded:
            console.print(
                "[bold red]Embeddings server has no models loaded.[/bold red]"
            )
            console.print(
                "Your OpenAI-compatible endpoint is reachable, but it reported: 'No models loaded'."
            )
            console.print("\nFix options:")
            console.print(
                "- LM Studio: open the Developer tab, load an *embedding* model, then set `EMBEDDINGS_MODEL` "
                "to a name returned by GET `/v1/models`."
            )
            console.print(
                "- CLI: run the LM Studio CLI `lms load <model>` (if you use the CLI workflow)."
            )
            console.print(
                "- Offline: set `EMBEDDINGS_PROVIDER=hash` to ingest without any server/API."
            )
            raise SystemExit(2)

        if is_model_issue:
            console.print("[bold red]Embeddings model configuration error.[/bold red]")
            console.print(
                "The server responded, but the configured `EMBEDDINGS_MODEL` looks invalid or not usable for embeddings."
            )
            console.print("\nFix options:")
            console.print(
                "- Verify `EMBEDDINGS_MODEL` matches an embedding-capable model from GET `/v1/models` on your endpoint."
            )
            console.print(
                "- If you intended to use OpenAI, set `EMBEDDINGS_PROVIDER=openai` and ensure `OPENAI_API_KEY` is set."
            )
            console.print("- Offline: set `EMBEDDINGS_PROVIDER=hash`.")
            raise SystemExit(2)

        raise


def main(argv: list[str] | None = None) -> None:
    console = Console()
    parser = argparse.ArgumentParser(
        prog="agenticrag-ingest",
        description=(
            "Ingest docs into the Chroma vector store. Provide a file path to ingest just that file, "
            "or a directory path to ingest all supported files under it."
        ),
    )
    parser.add_argument(
        "paths",
        nargs="*",
        help=(
            "One or more file/directory paths to ingest. If omitted, uses Settings.docs_dir."
        ),
    )
    args = parser.parse_args(argv)

    settings = load_settings()

    # Friendly warning for a common misconfiguration.
    if settings.embeddings_provider == "openai" and settings.openai_base_url:
        console.print(
            "[yellow]Note:[/yellow] `EMBEDDINGS_PROVIDER=openai` ignores `OPENAI_BASE_URL`. "
            "Set `EMBEDDINGS_PROVIDER=openai_compatible` (or `lmstudio`) if you intend to use a local server."
        )

    try:
        embeddings = build_embeddings(settings)
    except Exception as e:  # noqa: BLE001
        raise SystemExit(f"Embeddings config error: {e}")

    _preflight_embeddings(console, embeddings, settings)

    ingest_targets = args.paths or [settings.docs_dir]
    ingest_targets = [os.path.abspath(os.path.normpath(p)) for p in ingest_targets]

    count = ingest_paths(
        paths=ingest_targets,
        chroma_dir=settings.chroma_dir,
        embeddings=embeddings,
    )
    console.print(
        f"Ingested [bold]{count}[/bold] chunks from {', '.join(ingest_targets)}"
    )


if __name__ == "__main__":
    main()
