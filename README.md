# AgenticRAG

Multi-agent chatbot built with **LangGraph** + **RAG** + **MCP** + **long-term memory**.

## 1) Setup

Create/activate your venv (you already have `venv/`), then install:

```bash
D:/AgenticRAG/venv/Scripts/python.exe -m pip install -U pip
D:/AgenticRAG/venv/Scripts/python.exe -m pip install -e .
```

Create a `.env` file:

```bash
copy .env.example .env
```

Fill in `OPENAI_API_KEY`.

### Switching models (local + online)

This project supports multiple LLM backends via `.env`:

- `LLM_PROVIDER`: `openai` | `lmstudio` | `openai_compatible` | `gemini` | `mistral` | `groq`
- `LLM_MODEL`: the model name for that provider

Examples:

- Local LM Studio (OpenAI-compatible)
	- `LLM_PROVIDER=lmstudio`
	- `LLM_MODEL=<the model name LM Studio exposes>`
	- `OPENAI_BASE_URL=http://localhost:1234/v1`
	- `OPENAI_API_KEY=` (can be empty)

RAG note for LM Studio:

- RAG uses embeddings. LM Studio must have an *embedding model* loaded for `POST /v1/embeddings`.
- Set:
	- `EMBEDDINGS_PROVIDER=lmstudio`
	- `EMBEDDINGS_MODEL=<a model name shown by GET http://localhost:1234/v1/models>`

Important (LM Studio model swapping):

- Many LM Studio setups only keep *one* model loaded per server. If embedding requests cause your chat model to unload, run a second server/port for embeddings and set:
	- `OPENAI_BASE_URL=http://localhost:1234/v1` (chat)
	- `EMBEDDINGS_BASE_URL=http://localhost:1235/v1` (embeddings)

- Gemini
	- `LLM_PROVIDER=gemini`
	- `LLM_MODEL=gemini-2.5-pro`
	- `GOOGLE_API_KEY=...`

- Groq
	- `LLM_PROVIDER=groq`
	- `LLM_MODEL=llama-3.1-70b-versatile` (example)
	- `GROQ_API_KEY=...`

- Mistral
	- `LLM_PROVIDER=mistral`
	- `LLM_MODEL=mistral-large-latest` (example)
	- `MISTRAL_API_KEY=...`

If you want to change the MCP server launch command/args, edit these in `.env`:

- `MCP_SERVER_COMMAND`
- `MCP_SERVER_ARGS`

## 2) Add docs

Put your documents in:

- `data/docs/`

Plain `.txt` and `.md` are supported.

## 3) Ingest (build vector index)

```bash
agenticrag-ingest
```

## 4) Run the chatbot

```bash
agenticrag-chat
```

## Notes

- Vector store: Chroma (local folder `.chroma/`)
- Long-term memory: SQLite in `.memory/memory.sqlite3`
- MCP: two servers exist
	- Internal (used by this project’s chatbot): [src/agentic_rag/mcp_server.py](src/agentic_rag/mcp_server.py)
	- Standards-based MCP (for LM Studio / other IDE clients): [src/agentic_rag/mcp_server_std.py](src/agentic_rag/mcp_server_std.py)

## Expose MCP to other apps (LM Studio / IDEs)

Run the standards-based MCP server (stdio):

- `agenticrag-mcp-std`

Or directly:

- `D:/AgenticRAG/venv/Scripts/python.exe -m agentic_rag.mcp_server_std`

Then in the client (LM Studio / IDE that supports MCP stdio servers), configure:

- **Command**: `D:/AgenticRAG/venv/Scripts/python.exe`
- **Arguments**: `-m agentic_rag.mcp_server_std`

This exposes tools:

- `fs_list`
- `fs_read_text`
- `fs_search_text`
