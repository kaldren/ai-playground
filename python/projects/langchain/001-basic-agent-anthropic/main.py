import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic


def main() -> None:
    load_dotenv()  # finds .env in this folder or any parent folder

    # 1. The model: a wrapper around the Claude API.
    model = ChatAnthropic(model="claude-opus-5-5", max_tokens=16000)

    # 2. The agent: the model plus standing instructions. No tools yet.
    agent = create_agent(
        model=model,
        system_prompt="You are a friendly tutor. Answer in two sentences or fewer.",
    )

    # 3. Run it. The input and the result are both a dict with a list of messages.
    question = " ".join(sys.argv[1:]) or "My name is Sam. What is an AI agent?"
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    show("First call", result["messages"])

    # 4. A new call starts from nothing, so the agent has forgotten the first one.
    follow_up = {"role": "user", "content": "What did I just ask you?"}
    forgetful = agent.invoke({"messages": [follow_up]})
    show("Follow-up without history", forgetful["messages"])

    # 5. Send the earlier messages along, and it "remembers".
    remembering = agent.invoke({"messages": [*result["messages"], follow_up]})
    show("Follow-up with history", remembering["messages"])


def show(title: str, messages: list) -> None:
    print(f"\n=== {title} ===")
    for message in messages:
        print(f"[{message.type}] {message.text}")


if __name__ == "__main__":
    main()
