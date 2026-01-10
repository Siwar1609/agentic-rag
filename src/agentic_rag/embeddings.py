from __future__ import annotations

from typing import Any

from .config import Settings


def build_embeddings(settings: Settings) -> Any:
    """Build an embeddings model.

    For now we support OpenAI-compatible embeddings (including LM Studio).

    Configure via:
    - EMBEDDINGS_PROVIDER: openai | lmstudio | openai_compatible
    - EMBEDDINGS_MODEL: model name available on that endpoint
    - OPENAI_API_KEY (optional for LM Studio)
    - OPENAI_BASE_URL (required for LM Studio)
    """

    provider = (settings.embeddings_provider or "openai").lower()

    if provider in {"openai", "lmstudio", "openai_compatible"}:
        from langchain_openai import OpenAIEmbeddings

        if provider == "openai" and not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not set (needed for OpenAI embeddings).")

        if provider in {"lmstudio", "openai_compatible"} and not settings.openai_base_url:
            raise RuntimeError(
                "OPENAI_BASE_URL is not set (required for LM Studio/OpenAI-compatible embeddings)."
            )

        if not settings.embeddings_model:
            raise RuntimeError(
                "EMBEDDINGS_MODEL is not set. For LM Studio, open the Developer tab, load an embedding model, "
                "then set EMBEDDINGS_MODEL to a model name from GET /v1/models."
            )

        kwargs: dict[str, Any] = {
            "model": settings.embeddings_model,
        }
        if settings.openai_api_key:
            kwargs["api_key"] = settings.openai_api_key
        if settings.openai_base_url:
            kwargs["base_url"] = settings.openai_base_url

        return OpenAIEmbeddings(**kwargs)

    raise RuntimeError("Unsupported EMBEDDINGS_PROVIDER. Use: openai, lmstudio, openai_compatible")
