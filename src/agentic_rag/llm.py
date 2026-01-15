from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any
from urllib.parse import urljoin

import httpx

from .config import Settings


def looks_like_rate_limit_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    needles = [
        "resource_exhausted",
        "quota",
        "rate limit",
        "too many requests",
        "429",
    ]
    return any(n in msg for n in needles)


# Back-compat: older internal name.
_looks_like_rate_limit_error = looks_like_rate_limit_error


class FallbackChatModel:
    def __init__(self, primary: Any, fallback: Any | None):
        self._primary = primary
        self._fallback = fallback

    def invoke(self, input: Any, *args: Any, **kwargs: Any) -> Any:  # noqa: A002
        try:
            return self._primary.invoke(input, *args, **kwargs)
        except Exception as e:  # noqa: BLE001
            if self._fallback is None or not looks_like_rate_limit_error(e):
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


@dataclass
class _LLMResult:
    content: str


class OpenAICompatibleHttpCompletionsLLM:
    """Minimal OpenAI-compatible *completions* client.

    LM Studio can be configured to expose models via `/v1/completions`.
    Our agent code uses chat-style messages, so we render them into a single
    prompt string.
    """

    def __init__(
        self,
        *,
        base_url: str,
        model: str,
        api_key: str | None = None,
        temperature: float = 0.2,
        timeout_s: float = 120.0,
        max_tokens: int = 512,
    ) -> None:
        self.base_url = (base_url or "").strip()
        self.model = model
        self.api_key = (api_key or "").strip() or None
        self.temperature = float(temperature)
        self.timeout_s = float(timeout_s)
        self.max_tokens = int(max_tokens)

    def _endpoint(self) -> str:
        base = self.base_url.rstrip("/") + "/"
        return urljoin(base, "completions")

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _render_prompt(self, input: Any) -> str:
        # Supports: list[BaseMessage], plain string, or other objects.
        if isinstance(input, str):
            return input

        if isinstance(input, list):
            parts: list[str] = []
            for m in input:
                # LangChain messages expose `.type` and `.content`.
                role = getattr(m, "type", None) or getattr(m, "role", None)
                role = str(role or m.__class__.__name__).lower()
                content = getattr(m, "content", None)
                content = "" if content is None else str(content)

                if role in {"system", "systemmessage"}:
                    parts.append(f"SYSTEM: {content}")
                elif role in {"human", "humanmessage", "user"}:
                    parts.append(f"USER: {content}")
                elif role in {"ai", "aimessage", "assistant"}:
                    parts.append(f"ASSISTANT: {content}")
                else:
                    parts.append(f"{role.upper()}: {content}")

            # Encourage the model to continue as the assistant.
            parts.append("ASSISTANT:")
            return "\n\n".join(parts).strip() + "\n"

        return str(input)

    def invoke(self, input: Any, *args: Any, **kwargs: Any) -> Any:  # noqa: A002
        prompt = self._render_prompt(input)
        # Keep responses bounded; without `max_tokens` some servers may run long.
        max_tokens = int(
            (os.getenv("LMSTUDIO_MAX_TOKENS", "") or str(self.max_tokens)).strip()
            or self.max_tokens
        )
        timeout_s = float(
            (os.getenv("LMSTUDIO_TIMEOUT_S", "") or str(self.timeout_s)).strip()
            or self.timeout_s
        )
        payload: dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "temperature": self.temperature,
            "max_tokens": max_tokens,
            # Basic stop tokens for our prompt format.
            "stop": ["\nUSER:", "\nSYSTEM:", "\nASSISTANT:"],
        }

        with httpx.Client(timeout=timeout_s) as client:
            resp = client.post(self._endpoint(), headers=self._headers(), json=payload)
            resp.raise_for_status()
            data = resp.json()

        choices = data.get("choices") or []
        if not choices:
            raise RuntimeError(f"Unexpected completions response format: {data}")
        text = choices[0].get("text")
        if text is None:
            # Some servers may return chat-like `message` even on completions.
            msg = choices[0].get("message") or {}
            text = msg.get("content")
        return _LLMResult(content=str(text or "").strip())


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

    # Optional: force LM Studio/OpenAI-compatible to use `/v1/completions`.
    # This is off by default because most chat models expect `/v1/chat/completions`.
    use_completions = (
        os.getenv("LMSTUDIO_USE_COMPLETIONS", "") or ""
    ).strip().lower() in {
        "1",
        "true",
        "yes",
        "y",
        "on",
    }
    if use_completions and (settings.llm_provider or "").lower() in {
        "lmstudio",
        "openai_compatible",
    }:
        if not settings.openai_base_url:
            raise RuntimeError(
                "OPENAI_BASE_URL is not set (required for LM Studio/OpenAI-compatible completions)."
            )
        primary = OpenAICompatibleHttpCompletionsLLM(
            base_url=settings.openai_base_url,
            model=settings.llm_model,
            api_key=settings.openai_api_key or None,
            temperature=0.2,
            timeout_s=float(os.getenv("LMSTUDIO_TIMEOUT_S", "120") or "120"),
            max_tokens=int(os.getenv("LMSTUDIO_MAX_TOKENS", "512") or "512"),
        )

    fallback = None
    if settings.llm_fallback_provider:
        fb_model = settings.llm_fallback_model or settings.llm_model
        fallback = _build_single_llm(settings, settings.llm_fallback_provider, fb_model)

    return FallbackChatModel(primary=primary, fallback=fallback)
