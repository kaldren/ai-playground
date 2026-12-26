import operator
import sys
from typing import Annotated, Literal, TypedDict

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from pydantic import BaseModel, Field

MAX_TURNS = 7

ROLES = {
    "architect": "You propose a design and improve it when others find problems.",
    "critic": "You look for the biggest flaw in the current design. Say so if it is sound.",
    "tester": "You ask how the design could fail in production and how to test for that.",
}


class Next(BaseModel):
    speaker: Literal["architect", "critic", "tester", "finish"]
    reason: str = Field(description="A few words.")


class State(TypedDict):
    topic: str
    # 1. The shared chat. Everyone reads all of it and adds to the end.
    chat: Annotated[list[str], operator.add]
    decision: str


def build_graph(llm: ChatAnthropic):
    chooser = llm.with_structured_output(Next, method="json_schema")

    def transcript(state: State) -> str:
        chat = "\n\n".join(state["chat"]) or "Nobody has spoken yet."
        return f"Topic: {state['topic']}\n\nChat so far:\n{chat}"

    # 2. The manager doesn't join the debate. It only picks who speaks next.
    def manager(state: State) -> Command[Literal["architect", "critic", "tester", "decide"]]:
        if len(state["chat"]) >= MAX_TURNS:
            print("[manager] out of turns")
            return Command(goto="decide")
        choice = chooser.invoke(
            "You manage a design review. Pick who should speak next, or finish when "
            "everyone has spoken and the main objections are answered."
            f"\n\nRoles: {ROLES}\n\n{transcript(state)}"
        )
        print(f"[manager] next: {choice.speaker} ({choice.reason})")
        return Command(goto="decide" if choice.speaker == "finish" else choice.speaker)

    # 3. The participants differ only in their role.
    def participant(name: str):
        def speak(state: State) -> dict:
            message = llm.invoke(
                f"You are the {name} in a design review. {ROLES[name]} Reply to what others "
                f"said, in under 80 words of plain text.\n\n{transcript(state)}"
            ).text
            print(f"\n[{name}] {message}\n")
            return {"chat": [f"{name}: {message}"]}

        return speak

    def decide(state: State) -> dict:
        decision = llm.invoke(
            "Write down the outcome of this design review in under 150 words: the decision, "
            f"the reasons, and any open risks.\n\n{transcript(state)}"
        )
        return {"decision": decision.text}

    graph = StateGraph(State)
    graph.add_node("manager", manager)
    graph.add_node("decide", decide)
    for name in ROLES:
        graph.add_node(name, participant(name))
        graph.add_edge(name, "manager")
    graph.add_edge(START, "manager")
    graph.add_edge("decide", END)
    return graph.compile()


def main() -> None:
    load_dotenv()
    topic = " ".join(sys.argv[1:]) or (
        "Design image uploads for a small web app: users upload photos and see thumbnails."
    )
    graph = build_graph(ChatAnthropic(model="claude-opus-5-6", max_tokens=16000))
    result = graph.invoke({"topic": topic, "chat": []})
    print(f"\n=== Decision ===\n{result['decision']}")


if __name__ == "__main__":
    main()
