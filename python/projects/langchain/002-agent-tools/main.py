import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_anthropic import ChatAnthropic

# Made-up data that the model can't know without calling a tool.
COLLEAGUES = {
    "maria": "Europe/Sofia",
    "kenji": "Asia/Tokyo",
    "ana": "America/Sao_Paulo",
}


# 1. A tool is a Python function. The model never sees the code, only the name,
#    the docstring and the typed arguments, so those have to explain it.
@tool
def find_colleague(name: str) -> str:
    """Look up a colleague by first name and return their IANA timezone."""
    return COLLEAGUES.get(name.lower(), f"No colleague called {name}.")


@tool
def current_time(timezone: str) -> str:
    """Return the current date and time in an IANA timezone, such as Europe/Sofia."""
    try:
        return datetime.now(ZoneInfo(timezone)).strftime("%A %Y-%m-%d %H:%M")
    except (KeyError, ValueError):
        # Returned, not raised: the model reads this and can try again.
        return f"Unknown timezone: {timezone}"


def main() -> None:
    load_dotenv()
    question = " ".join(sys.argv[1:]) or "Is now a good time to call Maria?"

    print("=== What the model is told about each tool ===")
    for t in (find_colleague, current_time):
        print(f"{t.name}({', '.join(t.args)}): {t.description}")

    model = ChatAnthropic(model="claude-opus-5-5", max_tokens=16000)
    system_prompt = "You are a helpful assistant. Answer in two sentences or fewer."

    # 2. The lesson 1 agent: no tools, so it can only answer from its training.
    without_tools = create_agent(model=model, system_prompt=system_prompt)
    run("Without tools", without_tools, question)

    # 3. The same agent with tools. This is the only line that changes.
    with_tools = create_agent(
        model=model,
        tools=[find_colleague, current_time],
        system_prompt=system_prompt,
    )
    run("With tools", with_tools, question)


def run(title: str, agent, question: str) -> None:
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})

    print(f"\n=== {title} ===")
    for message in result["messages"]:
        if message.text:
            print(f"[{message.type}] {message.text}")
        # An AI message can ask for tools instead of (or as well as) answering.
        for call in getattr(message, "tool_calls", []):
            print(f"[ai wants a tool] {call['name']}({call['args']})")


if __name__ == "__main__":
    main()
