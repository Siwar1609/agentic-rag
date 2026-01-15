from __future__ import annotations

import os
import sys
import time
import uuid
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from langchain_core.messages import HumanMessage

from .config import Settings, load_settings
from .embeddings import build_embeddings
from .graph import build_graph
from .llm import build_llm
from .memory import SqliteLongTermMemory


def _progress(msg: str) -> None:
    """Write a startup progress line to stderr.

    This is intentionally stderr-only so it does not interfere with stdio MCP.
    """

    v = (os.getenv("AGENTICRAG_STARTUP_PROGRESS", "1") or "1").strip().lower()
    if v in {"0", "false", "no", "off"}:
        return
    try:
        sys.stderr.write(f"[agenticrag] {msg}\n")
        sys.stderr.flush()
    except Exception:
        # Never fail startup due to logging issues.
        return


@dataclass
class Runtime:
    settings: Settings
    llm: Any
    graph: Any
    memory: SqliteLongTermMemory
    _embeddings: Any | None = field(default=None, init=False, repr=False)

    def preload(self) -> None:
        """Best-effort warmup.

        For hosted models this validates credentials; for local OpenAI-compatible
        servers this validates connectivity.
        """

        # LLM warmup (tiny call). Some providers may still charge tokens.
        t0 = time.perf_counter()
        _progress(
            f"Warming up LLM (provider={self.settings.llm_provider}, model={self.settings.llm_model})…"
        )
        try:
            _ = self.llm.invoke([HumanMessage(content="ping")])
        except Exception as e:  # noqa: BLE001
            raise RuntimeError(f"LLM preflight failed: {e}") from e
        _progress(f"LLM warmup OK ({time.perf_counter() - t0:.2f}s)")

    def get_embeddings(self) -> Any:
        """Build (and cache) embeddings on first use.

        This is intentionally lazy so you can run chat with LM Studio even if you
        haven't configured an embeddings model yet.
        """

        if self._embeddings is None:
            self._embeddings = build_embeddings(self.settings)
        return self._embeddings


def preload_runtime(
    *, preload_llm: bool = True, preload_embeddings: bool = False
) -> None:
    """Best-effort startup warmup.

    - Always warms up the configured LLM (credentials/connectivity).
    - Optionally preflights embeddings so ingest endpoints fail early.

    Raises RuntimeError on failures so callers can decide whether to
    abort startup or just log a warning and continue.
    """

    t_all = time.perf_counter()
    _progress("Initializing runtime…")
    t0 = time.perf_counter()
    rt = get_runtime()
    _progress(f"Runtime initialized ({time.perf_counter() - t0:.2f}s)")

    if preload_llm:
        rt.preload()

    if preload_embeddings:
        _progress(
            "Warming up embeddings (this validates config/connectivity; may hit embeddings server)…"
        )
        # LM Studio commonly allows only one loaded model per server.
        # If embeddings share the same endpoint as the chat LLM, an embeddings request
        # can cause the server to unload/swap the chat model ("eject" it).
        if (
            (rt.settings.llm_provider or "").lower()
            in {"lmstudio", "openai_compatible"}
            and (rt.settings.embeddings_provider or "").lower()
            in {"lmstudio", "openai_compatible"}
            and (rt.settings.openai_base_url or "").strip()
            and (rt.settings.embeddings_base_url or rt.settings.openai_base_url).strip()
            == (rt.settings.openai_base_url or "").strip()
        ):
            raise RuntimeError(
                "Embeddings warmup would hit the same LM Studio endpoint as the chat LLM, "
                "which can unload the chat model. To keep BOTH loaded, run a separate embeddings "
                "server/port and set EMBEDDINGS_BASE_URL to it (leave OPENAI_BASE_URL for chat)."
            )

        try:
            t1 = time.perf_counter()
            embeddings = rt.get_embeddings()
            # Many embeddings providers expose embed_query; a tiny request validates config.
            embeddings.embed_query("embeddings_preflight")
        except Exception as e:  # noqa: BLE001
            raise RuntimeError(f"Embeddings preflight failed: {e}") from e
        _progress(
            f"Embeddings warmup OK ({time.perf_counter() - t1:.2f}s) "
            f"(provider={rt.settings.embeddings_provider}, model={rt.settings.embeddings_model})"
        )

    _progress(f"Startup warmup complete ({time.perf_counter() - t_all:.2f}s)")


@lru_cache(maxsize=1)
def get_runtime() -> Runtime:
    settings = load_settings()
    llm = build_llm(settings)
    memory = SqliteLongTermMemory(settings.memory_db)

    rt = Runtime(settings=settings, llm=llm, graph=None, memory=memory)  # type: ignore[arg-type]
    rt.graph = build_graph(settings, llm=llm, get_embeddings=rt.get_embeddings)
    return rt


def ensure_session_id(session_id: str | None) -> str:
    return session_id or str(uuid.uuid4())
