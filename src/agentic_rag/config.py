from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    llm_provider: str
    llm_model: str

    llm_fallback_provider: str
    llm_fallback_model: str

    embeddings_provider: str
    embeddings_model: str
    embeddings_base_url: str

    # Provider-specific credentials/config
    openai_api_key: str
    openai_base_url: str
    google_api_key: str
    groq_api_key: str
    mistral_api_key: str

    chroma_dir: str
    memory_db: str
    docs_dir: str

    mcp_server_command: str
    mcp_server_args: list[str]


def load_settings() -> Settings:
    load_dotenv(override=False)

    llm_provider = os.getenv("LLM_PROVIDER", "gemini").strip().lower()
    llm_model = os.getenv("LLM_MODEL", "").strip()
    if not llm_model:
        if llm_provider == "gemini":
            llm_model = "gemini-2.5-pro"
        elif llm_provider in {"openai", "lmstudio", "openai_compatible"}:
            llm_model = (
                os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
            )
        else:
            # Keep a safe, explicit default for other providers.
            llm_model = "gemini-2.5-pro"

    openai_api_key = os.getenv("OPENAI_API_KEY", "").strip()
    openai_base_url = os.getenv("OPENAI_BASE_URL", "").strip()
    google_api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
    mistral_api_key = os.getenv("MISTRAL_API_KEY", "").strip()

    llm_fallback_provider = os.getenv("LLM_FALLBACK_PROVIDER", "").strip().lower()
    llm_fallback_model = os.getenv("LLM_FALLBACK_MODEL", "").strip()

    embeddings_provider = os.getenv("EMBEDDINGS_PROVIDER", "").strip().lower()
    embeddings_model = os.getenv("EMBEDDINGS_MODEL", "").strip()
    embeddings_base_url = os.getenv("EMBEDDINGS_BASE_URL", "").strip()

    # Reasonable defaults:
    # - If chat is LM Studio/openai-compatible, default embeddings provider to that.
    # - Otherwise default embeddings provider to OpenAI (user can override).
    if not embeddings_provider:
        if llm_provider in {"lmstudio", "openai_compatible"}:
            embeddings_provider = "lmstudio"
        else:
            embeddings_provider = "openai"

    # Default embeddings model only for OpenAI (LM Studio varies by loaded model).
    if not embeddings_model and embeddings_provider == "openai":
        embeddings_model = os.getenv(
            "OPENAI_EMBEDDINGS_MODEL", "text-embedding-3-small"
        ).strip()

    # Back-compat: if EMBEDDINGS_BASE_URL is not specified, reuse OPENAI_BASE_URL.
    if not embeddings_base_url:
        embeddings_base_url = openai_base_url

    chroma_dir = os.getenv("CHROMA_DIR", ".chroma").strip()
    memory_db = os.getenv("MEMORY_DB", ".memory/memory.sqlite3").strip()
    docs_dir = os.getenv("DOCS_DIR", "data/docs").strip()

    mcp_server_command = os.getenv("MCP_SERVER_COMMAND", "").strip()
    mcp_args_raw = os.getenv("MCP_SERVER_ARGS", "").strip()
    mcp_server_args = [a for a in mcp_args_raw.split() if a]

    return Settings(
        llm_provider=llm_provider,
        llm_model=llm_model,
        llm_fallback_provider=llm_fallback_provider,
        llm_fallback_model=llm_fallback_model,
        embeddings_provider=embeddings_provider,
        embeddings_model=embeddings_model,
        embeddings_base_url=embeddings_base_url,
        openai_api_key=openai_api_key,
        openai_base_url=openai_base_url,
        google_api_key=google_api_key,
        groq_api_key=groq_api_key,
        mistral_api_key=mistral_api_key,
        chroma_dir=chroma_dir,
        memory_db=memory_db,
        docs_dir=docs_dir,
        mcp_server_command=mcp_server_command,
        mcp_server_args=mcp_server_args,
    )
