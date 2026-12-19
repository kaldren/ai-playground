import time
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import AIMessageChunk
from langchain.tools import tool
from langchain_anthropic import ChatAnthropic
from langgraph.checkpoint.memory import InMemorySaver


@tool
def current_time(timezone: str) -> str:
    """Return the current date and time in an IANA timezone, such as Europe/Sofia."""
    try:
        return datetime.now(ZoneInfo(timezone)).strftime("%A %Y-%m-%d %H:%M")
    except (KeyError, ValueError):
        return f"Unknown timezone: {timezone}"


def main() -> None:
    load_dotenv()
    agent = create_agent(
        model=ChatAnthropic(model="claude-opus-5-5", max_tokens=16000),
        tools=[current_time],
        system_prompt="You are a helpful assistant. Keep your answers short.",
        checkpointer=InMemorySaver(),
    )

    # A real chat: memory from lesson 3, plus a loop that reads your input.
    print("Chat with the agent. Press Enter on an empty line to stop.")
    while True:
        try:
            text = input("\n> ").strip()
        except EOFError:
            break
        if not text:
            break
        reply(agent, text)


def reply(agent, text: str) -> None:
    started = time.perf_counter()
    first_word_at = None
    thinking = False

    # 1. .stream() instead of .invoke(): you get pieces as they happen.
    for chunk in agent.stream(
        {"messages": [{"role": "user", "content": text}]},
        config={"configurable": {"thread_id": "me"}},
        stream_mode=["messages", "updates"],
        version="v2",
    ):
        # 2. "messages" chunks: the answer, a few characters at a time.
        if chunk["type"] == "messages":
            token, _ = chunk["data"]
            if not isinstance(token, AIMessageChunk):
                continue
            # The model may think before it writes. Say so, or it looks stuck.
            if not thinking and any(b["type"] == "reasoning" for b in token.content_blocks):
                thinking = True
                print("[thinking...]", flush=True)
            if token.text:
                first_word_at = first_word_at or time.perf_counter()
                print(token.text, end="", flush=True)

        # 3. "updates" chunks: one per finished step of the agent loop.
        elif chunk["type"] == "updates":
            for step, data in chunk["data"].items():
                message = data["messages"][-1]
                for call in getattr(message, "tool_calls", []):
                    print(f"[calling {call['name']} {call['args']}]")
                if step == "tools":
                    print(f"[got {message.text}]")

    total = time.perf_counter() - started
    waited = (first_word_at or time.perf_counter()) - started
    print(f"\n(first words after {waited:.1f}s, finished after {total:.1f}s)")


if __name__ == "__main__":
    main()
