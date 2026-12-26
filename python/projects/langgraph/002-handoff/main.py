from typing import NotRequired

from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import wrap_model_call
from langchain.messages import AIMessage, ToolMessage
from langchain.tools import ToolRuntime, tool
from langchain_anthropic import ChatAnthropic
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, StateGraph
from langgraph.types import Command

# Made-up bookings, standing in for a real system.
BOOKINGS = {
    "SOF123": {"route": "Sofia to London", "charges": [120, 120], "refunded": 0},
    "TYO456": {"route": "Tokyo to Paris", "charges": [640], "refunded": 0},
}


# 1. The state remembers who is talking to the user, as well as the messages.
class SupportState(AgentState):
    active_agent: NotRequired[str]


# Claude's thinking blocks only work with the prompt and tools that produced them,
# so the next agent gets the conversation without them.
def without_thinking(messages: list) -> list:
    return [
        m.model_copy(
            update={
                "content": [
                    block
                    for block in m.content
                    if not (isinstance(block, dict) and "thinking" in block.get("type", ""))
                ]
            }
        )
        if isinstance(m, AIMessage) and isinstance(m.content, list)
        else m
        for m in messages
    ]


# 2. A handoff is a tool. Calling it jumps to another node in the parent graph.
def handoff_to(agent: str, when: str):
    @tool(f"handoff_to_{agent}", description=f"Hand the conversation to {agent}. {when}")
    def handoff(runtime: ToolRuntime) -> Command:
        print(f"    [handoff to {agent}]")
        done = ToolMessage(f"You are now the {agent} agent.", tool_call_id=runtime.tool_call_id)
        return Command(
            graph=Command.PARENT,
            goto=agent,
            update={
                "active_agent": agent,
                "messages": [*without_thinking(runtime.state["messages"]), done],
            },
        )

    return handoff


@tool
def look_up_booking(code: str) -> str:
    """Show the route, charges and refunds in EUR for a booking code."""
    return str(BOOKINGS.get(code.upper(), "No such booking."))


@tool
def refund_duplicate_charge(code: str) -> str:
    """Refund a booking that was charged twice for the same amount."""
    booking = BOOKINGS.get(code.upper())
    if booking is None:
        return "No such booking."
    # The rule lives in code, so no conversation can talk the agent out of it.
    charges = booking["charges"]
    if booking["refunded"] or len(charges) == len(set(charges)):
        return "Refused: there is no unrefunded duplicate charge."
    booking["refunded"] = charges[-1]
    return f"Refunded {charges[-1]} EUR."


# A handoff leaves the agent at once, so it must be the only tool call in its turn.
@wrap_model_call
def one_tool_at_a_time(request, handler):
    return handler(request.override(model_settings={"parallel_tool_calls": False}))


def build_graph(llm: ChatAnthropic):
    def agent(role: str, tools: list):
        return create_agent(
            model=llm,
            tools=tools,
            state_schema=SupportState,
            middleware=[one_tool_at_a_time],
            system_prompt=f"You work in airline support chat. {role} Reply in one or two "
            "sentences. Hand off without announcing it when another agent fits better.",
        )

    to_billing = handoff_to("billing", "For questions about charges and payments.")
    to_refund = handoff_to("refund", "When the customer wants money back.")

    # 3. Each specialist is a node with its own prompt and its own tools.
    graph = StateGraph(SupportState)
    graph.add_node(
        "triage",
        agent("You greet customers and find out what they need.", [to_billing, to_refund]),
    )
    graph.add_node(
        "billing",
        agent("You explain charges. You can't give refunds.", [look_up_booking, to_refund]),
    )
    graph.add_node(
        "refund",
        agent(
            "You handle refunds. Only refund when the customer asks for it.",
            [look_up_booking, refund_duplicate_charge, to_billing],
        ),
    )

    # 4. A new message goes straight to whoever had the conversation last.
    graph.add_conditional_edges(
        START,
        lambda state: state.get("active_agent", "triage"),
        ["triage", "billing", "refund"],
    )
    return graph.compile(checkpointer=InMemorySaver())


def main() -> None:
    load_dotenv()
    graph = build_graph(ChatAnthropic(model="claude-opus-5-6", max_tokens=16000))
    config = {"configurable": {"thread_id": "customer-1"}}

    print("Airline support. Press Enter on an empty line to stop.")
    while True:
        try:
            text = input("\n> ").strip()
        except EOFError:
            break
        if not text:
            break
        result = graph.invoke({"messages": [{"role": "user", "content": text}]}, config)
        print(f"[{result.get('active_agent', 'triage')}] {result['messages'][-1].text}")


if __name__ == "__main__":
    main()
