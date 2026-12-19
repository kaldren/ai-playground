from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from langchain.agents import create_agent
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

    # 1. A checkpointer saves the conversation after every step. This one keeps
    #    it in this process's memory, so it is gone when the script ends.
    agent = create_agent(
        model=ChatAnthropic(model="claude-opus-5-5", max_tokens=16000),
        tools=[current_time],
        system_prompt="You are a helpful assistant. Answer in two sentences or fewer.",
        checkpointer=InMemorySaver(),
    )

    # 2. The thread_id says which conversation a message belongs to.
    #    Each call sends only the new message, never the history.
    ask(agent, "sam", "Hi, I'm Sam and I live in Sofia.")
    ask(agent, "sam", "What time is it where I live?")

    # 3. A different thread_id is a different conversation.
    ask(agent, "visitor", "What's my name?")

    # 4. Switching back picks up where the first conversation left off.
    ask(agent, "sam", "What's my name?")

    # 5. Look inside: everything saved for one thread.
    print("\n=== Saved in thread 'sam' ===")
    for message in agent.get_state(config_for("sam")).values["messages"]:
        calls = [call["name"] for call in getattr(message, "tool_calls", [])]
        print(f"[{message.type}] {message.text}", f"-> asks for {calls}" if calls else "")


def config_for(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def ask(agent, thread_id: str, text: str) -> None:
    result = agent.invoke(
        {"messages": [{"role": "user", "content": text}]},
        config_for(thread_id),
    )
    answer = result["messages"][-1]
    print(f"\n[{thread_id}] {text}")
    print(f"[ai] {answer.text}")
    print(f"     ({answer.usage_metadata['input_tokens']} input tokens)")


if __name__ == "__main__":
    main()
