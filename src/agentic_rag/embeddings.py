from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from urllib.parse import urljoin
from typing import Any

import httpx

from .config import Settings


class HashEmbeddings:
    """Deterministic, offline embeddings.

    Useful when you don't have an embeddings endpoint reachable.
    Not semantically meaningful, but stable across runs.
    """

    def __init__(self, dim: int = 384, salt: str = "agenticrag") -> None:
        self.dim = dim
        self.salt = salt

    def _embed_one(self, text: str) -> list[float]:
        needed_bytes = self.dim * 4
        out = bytearray()
        counter = 0
        base = (self.salt + "\n" + text).encode("utf-8", errors="ignore")

        while len(out) < needed_bytes:
            out.extend(hashlib.sha256(base + counter.to_bytes(4, "little")).digest())
            counter += 1

        vec: list[float] = []
        for i in range(self.dim):
            chunk = out[i * 4 : (i + 1) * 4]
            val = int.from_bytes(chunk, "little", signed=False)
            vec.append((val / 2**31) - 1.0)

        norm = math.sqrt(sum(x * x for x in vec))
        if norm > 0:
            vec = [x / norm for x in vec]
        return vec

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_one(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed_one(text)


@dataclass
class OpenAICompatibleHttpEmbeddings:
    """Minimal embeddings client for OpenAI-compatible servers (incl. LM Studio).

    Uses direct HTTP calls and always sends `input` as strings, which is required
    by LM Studio. This avoids SDK behaviors that may send token IDs.
    """

    base_url: str
    model: str
    api_key: str | None = None
    timeout_s: float = 60.0

    def _endpoint(self) -> str:
        base = self.base_url.rstrip("/") + "/"
        # Works for both base_url='http://..../v1' and base_url='http://.../'
        return urljoin(base, "embeddings")

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _embed(self, inputs: list[str]) -> list[list[float]]:
        payload: dict[str, Any] = {
            "model": self.model,
            "input": inputs,
            # Prefer float arrays (LM Studio-friendly). If the server ignores it, that's fine.
            "encoding_format": "float",
        }
        with httpx.Client(timeout=self.timeout_s) as client:
            resp = client.post(self._endpoint(), headers=self._headers(), json=payload)
            resp.raise_for_status()
            data = resp.json()

        items = data.get("data") or []
        out: list[list[float]] = []
        for item in items:
            emb = item.get("embedding")
            if not isinstance(emb, list):
                raise RuntimeError(f"Unexpected embeddings response format: {item}")
            out.append([float(x) for x in emb])
        if len(out) != len(inputs):
            raise RuntimeError(
                f"Embeddings response length mismatch: expected {len(inputs)}, got {len(out)}"
            )
        return out

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed([str(t) for t in texts])

    def embed_query(self, text: str) -> list[float]:
        return self._embed([str(text)])[0]


def build_embeddings(settings: Settings) -> Any:
    """Build an embeddings model.

    For now we support OpenAI-compatible embeddings (including LM Studio).

    Configure via:
    - EMBEDDINGS_PROVIDER: openai | lmstudio | openai_compatible
    - EMBEDDINGS_MODEL: model name available on that endpoint
    - OPENAI_API_KEY (optional for LM Studio)
    - EMBEDDINGS_BASE_URL (recommended for LM Studio; defaults to OPENAI_BASE_URL)
    """

    provider = (settings.embeddings_provider or "openai").lower()

    if provider in {"hash", "offline", "local"}:
        return HashEmbeddings()

    if provider in {"openai", "lmstudio", "openai_compatible"}:
        if not settings.embeddings_model:
            raise RuntimeError(
                "EMBEDDINGS_MODEL is not set. For LM Studio, open the Developer tab, load an embedding model, "
                "then set EMBEDDINGS_MODEL to a model name from GET /v1/models."
            )

        if provider == "openai":
            if not settings.openai_api_key:
                raise RuntimeError(
                    "OPENAI_API_KEY is not set (needed for OpenAI embeddings)."
                )
            base_url = "https://api.openai.com/v1"
            return OpenAICompatibleHttpEmbeddings(
                base_url=base_url,
                model=settings.embeddings_model,
                api_key=settings.openai_api_key,
            )

        # LM Studio / OpenAI-compatible
        base_url = settings.embeddings_base_url or settings.openai_base_url
        if not base_url:
            raise RuntimeError(
                "EMBEDDINGS_BASE_URL is not set (required for LM Studio/OpenAI-compatible embeddings). "
                "Set EMBEDDINGS_BASE_URL (or OPENAI_BASE_URL for backward compatibility)."
            )
        return OpenAICompatibleHttpEmbeddings(
            base_url=base_url,
            model=settings.embeddings_model,
            api_key=settings.openai_api_key or None,
        )

    raise RuntimeError(
        "Unsupported EMBEDDINGS_PROVIDER. Use: openai, lmstudio, openai_compatible, hash"
    )
