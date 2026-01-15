from __future__ import annotations

import argparse
import uuid

from langchain_core.messages import HumanMessage
from rich.console import Console

from .config import load_settings
from .runtime import get_runtime


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="agenticrag-chat",
        description="Interactive AgenticRAG chatbot CLI",
    )
    parser.add_argument(
        "--no-preload",
        action="store_true",
        help="(No-op) Kept for compatibility with the launcher.",
    )
    emb_group = parser.add_mutually_exclusive_group()
    emb_group.add_argument(
        "--preload-embeddings",
        action="store_true",
        help="(Deprecated; embeddings are preloaded by default)",
    )
    emb_group.add_argument(
        "--no-preload-embeddings",
        action="store_true",
        help="(No-op) Kept for compatibility with the launcher.",
    )
    args = parser.parse_args(argv)

    console = Console()

    with console.status("Loading configuration (.env)…", spinner="dots"):
        settings = load_settings()

    try:
        with console.status(
            (
                "Initializing runtime… "
                f"(LLM_PROVIDER={settings.llm_provider}, LLM_MODEL={settings.llm_model})"
            ),
            spinner="dots",
        ):
            rt = get_runtime()

        console.print(
            "[green]Ready.[/green] "
            "(Model warmup is performed only by the launcher; this CLI does not preload.)"
        )
    except Exception as e:  # noqa: BLE001
        console.print(f"[red]Startup failed:[/red] {e}")
        console.print(
            "Fix options:\n"
            "- For Gemini: set GOOGLE_API_KEY and LLM_PROVIDER=gemini\n"
            "- For LM Studio: set LLM_PROVIDER=lmstudio and OPENAI_BASE_URL=http://localhost:1234/v1\n"
        )
        raise SystemExit(2)

    session_id = str(uuid.uuid4())
    memory = rt.memory
    app = rt.graph

    console.print("AgenticRAG chat. Type 'exit' to quit.")

    while True:
        user_text = console.input("\nYou> ").strip()
        if not user_text:
            continue
        if user_text.lower() in {"exit", "quit"}:
            break

        memory.append_turn(session_id, "user", user_text)
        recent = memory.get_recent_turns(session_id, limit=20)

        messages = []
        for t in recent:
            if t.role == "user":
                messages.append(HumanMessage(content=t.content))
            else:
                # store assistant as plain message text; we only need it as history context
                messages.append({"type": "ai", "content": t.content})

        # normalize messages (LangChain messages expect BaseMessage objects)
        normalized = []
        for m in messages:
            if isinstance(m, HumanMessage):
                normalized.append(m)
            else:
                normalized.append(
                    __import__("langchain_core.messages").messages.AIMessage(
                        content=m["content"]
                    )
                )

        state = {
            "messages": normalized,
            "session_id": session_id,
            "profile": memory.get_profile(),
        }

        try:
            with console.status("Thinking…", spinner="dots"):
                out = app.invoke(state)

            ai_msg = out["messages"][-1].content
            memory.append_turn(session_id, "assistant", ai_msg)
            console.print(f"\nAssistant> {ai_msg}")
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            if (
                "resource_exhausted" in msg.lower()
                or "quota" in msg.lower()
                or "429" in msg
            ):
                console.print(
                    "\n[red]LLM request failed due to quota/rate-limit.[/red]\n"
                    "Fix options:\n"
                    "- Switch `.env` to a different provider (e.g. `LLM_PROVIDER=lmstudio` + `OPENAI_BASE_URL=http://localhost:1234/v1`)\n"
                    "- Or set `LLM_FALLBACK_PROVIDER` / `LLM_FALLBACK_MODEL` for automatic fallback\n"
                )
            else:
                console.print(f"\n[red]Error:[/red] {e}")


if __name__ == "__main__":
    main()
