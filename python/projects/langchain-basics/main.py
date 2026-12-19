import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic


def current_time(timezone: str) -> str:
    """Return the current date and time in an IANA timezone, such as Europe/Sofia."""
    try:
        return datetime.now(ZoneInfo(timezone)).strftime("%A %Y-%m-%d %H:%M")
    except (KeyError, ValueError):
        return f"Unknown timezone: {timezone}"


def word_count(text: str) -> int:
    """Count the words in a piece of text."""
    return len(text.split())


def main() -> None:
    load_dotenv()

    agent = create_agent(
        model=ChatAnthropic(model="claude-opus-5-5", max_tokens=16000),
        tools=[current_time, word_count],
        system_prompt="You are a helpful assistant. Keep your answers concise.",
    )

    prompt = " ".join(sys.argv[1:]) or "What time is it in Sofia and in Tokyo?"
    result = agent.invoke({"messages": [{"role": "user", "content": prompt}]})

    # The result holds the whole conversation, so the tool calls are visible too.
    for message in result["messages"]:
        for call in getattr(message, "tool_calls", []):
            print(f"[tool] {call['name']}({call['args']})")
    print(result["messages"][-1].text)


if __name__ == "__main__":
    main()
