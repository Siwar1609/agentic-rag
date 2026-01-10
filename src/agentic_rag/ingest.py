from __future__ import annotations

from rich.console import Console

from .config import load_settings
from .embeddings import build_embeddings
from .rag import ingest_docs


def main() -> None:
    console = Console()
    settings = load_settings()

    try:
        embeddings = build_embeddings(settings)
    except Exception as e:  # noqa: BLE001
        raise SystemExit(f"Embeddings config error: {e}")

    count = ingest_docs(
        docs_dir=settings.docs_dir,
        chroma_dir=settings.chroma_dir,
        embeddings=embeddings,
    )
    console.print(f"Ingested [bold]{count}[/bold] chunks from {settings.docs_dir}")


if __name__ == "__main__":
    main()
