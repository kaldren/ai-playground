import sys

from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langchain_anthropic import ChatAnthropic


# 1. AgentState already contains "messages". Extend it with data your agent needs.
class GreetingState(AgentState):
    user_name: str


# 2. Middleware can read custom fields from the state before the model runs.
@dynamic_prompt
def greeting_prompt(request: ModelRequest) -> str:
    return (
        "You are a helpful assistant. "
        f"Address the user as {request.state['user_name']} and keep the reply short."
    )


def main() -> None:
    load_dotenv()
    user_name = " ".join(sys.argv[1:]) or "Sam"

    agent = create_agent(
        model=ChatAnthropic(model="claude-opus-5-5", max_tokens=16000),
        state_schema=GreetingState,
        middleware=[greeting_prompt],
    )

    # 3. The input follows GreetingState: messages plus the custom field.
    result = agent.invoke(
        {
            "messages": [{"role": "user", "content": "Say hello."}],
            "user_name": user_name,
        }
    )

    print(f"[state user_name] {result['user_name']}")
    print(f"[ai] {result['messages'][-1].text}")


if __name__ == "__main__":
    main()
