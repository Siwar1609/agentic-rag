from __future__ import annotations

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
        try:
            _ = self.llm.invoke([HumanMessage(content="ping")])
        except Exception as e:  # noqa: BLE001
            raise RuntimeError(f"LLM preflight failed: {e}") from e

    def get_embeddings(self) -> Any:
        """Build (and cache) embeddings on first use.

        This is intentionally lazy so you can run chat with LM Studio even if you
        haven't configured an embeddings model yet.
        """

        if self._embeddings is None:
            self._embeddings = build_embeddings(self.settings)
        return self._embeddings


@lru_cache(maxsize=1)
def get_runtime() -> Runtime:
    settings = load_settings()
    llm = build_llm(settings)
    graph = build_graph(settings, llm=llm)
    memory = SqliteLongTermMemory(settings.memory_db)
    return Runtime(settings=settings, llm=llm, graph=graph, memory=memory)


def ensure_session_id(session_id: str | None) -> str:
    return session_id or str(uuid.uuid4())
