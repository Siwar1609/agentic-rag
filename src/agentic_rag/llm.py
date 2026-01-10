from __future__ import annotations

from typing import Any

from .config import Settings


def _looks_like_rate_limit_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    needles = [
        "resource_exhausted",
        "quota",
        "rate limit",
        "too many requests",
        "429",
    ]
    return any(n in msg for n in needles)


class FallbackChatModel:
    def __init__(self, primary: Any, fallback: Any | None):
        self._primary = primary
        self._fallback = fallback

    def invoke(self, input: Any, *args: Any, **kwargs: Any) -> Any:  # noqa: A002
        try:
            return self._primary.invoke(input, *args, **kwargs)
        except Exception as e:  # noqa: BLE001
            if self._fallback is None or not _looks_like_rate_limit_error(e):
                raise
            return self._fallback.invoke(input, *args, **kwargs)


def _build_single_llm(settings: Settings, provider: str, model: str) -> Any:
    provider = (provider or "openai").lower()

    if provider in {"openai", "lmstudio", "openai_compatible"}:
        from langchain_openai import ChatOpenAI

        if provider == "openai" and not settings.openai_api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Set OPENAI_API_KEY (or switch LLM_PROVIDER to lmstudio)."
            )

        kwargs: dict[str, Any] = {
            "model": model,
            "temperature": 0.2,
        }
        if settings.openai_api_key:
            kwargs["api_key"] = settings.openai_api_key
        if settings.openai_base_url:
            kwargs["base_url"] = settings.openai_base_url
        return ChatOpenAI(**kwargs)

    if provider == "groq":
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is not set.")
        from langchain_groq import ChatGroq

        return ChatGroq(
            api_key=settings.groq_api_key,
            model=model,
            temperature=0.2,
        )

    if provider == "gemini":
        if not settings.google_api_key:
            raise RuntimeError("GOOGLE_API_KEY is not set.")
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            google_api_key=settings.google_api_key,
            model=model,
            temperature=0.2,
        )

    if provider == "mistral":
        if not settings.mistral_api_key:
            raise RuntimeError("MISTRAL_API_KEY is not set.")
        from langchain_mistralai import ChatMistralAI

        return ChatMistralAI(
            api_key=settings.mistral_api_key,
            model=model,
            temperature=0.2,
        )

    raise RuntimeError(
        "Unsupported LLM_PROVIDER. Use one of: openai, lmstudio, openai_compatible, groq, gemini, mistral"
    )


def build_llm(settings: Settings) -> Any:
    """Create an LLM client based on environment configuration.

    Supported providers (set `LLM_PROVIDER`):
    - `openai`
    - `lmstudio` (OpenAI-compatible local server)
    - `openai_compatible` (alias of lmstudio)
    - `groq`
    - `gemini`
    - `mistral`
    """

    primary = _build_single_llm(settings, settings.llm_provider, settings.llm_model)

    fallback = None
    if settings.llm_fallback_provider:
        fb_model = settings.llm_fallback_model or settings.llm_model
        fallback = _build_single_llm(settings, settings.llm_fallback_provider, fb_model)

    return FallbackChatModel(primary=primary, fallback=fallback)
