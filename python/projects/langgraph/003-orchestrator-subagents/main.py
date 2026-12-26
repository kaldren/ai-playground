import operator
import sys
from typing import Annotated, Literal, TypedDict

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, Send
from pydantic import BaseModel, Field

MAX_ROUNDS = 2
MAX_TASKS = 3


class Plan(BaseModel):
    tasks: list[str] = Field(
        description=f"Up to {MAX_TASKS} research tasks. Empty when the findings are enough."
    )


class State(TypedDict):
    question: str
    rounds: int
    # 1. Subagents finish in parallel. operator.add joins their lists instead of
    #    letting one overwrite another.
    findings: Annotated[list[str], operator.add]
    report: str


class SubagentInput(TypedDict):
    task: str


def build_graph(llm: ChatAnthropic):
    planner = llm.with_structured_output(Plan, method="json_schema")
    # Web search runs on Anthropic's side, so there is no tool loop to write.
    researcher = llm.bind_tools(
        [{"type": "web_search_20250305", "name": "web_search", "max_uses": 2}]
    )

    # 2. The lead decides at run time how many subagents to start, and on what.
    def lead(state: State) -> Command[Literal["subagent", "report"]]:
        if state["rounds"] >= MAX_ROUNDS:
            return Command(goto="report")
        plan = planner.invoke(
            "You lead a research team. Split the question into separate tasks that can be "
            "researched at the same time. Each researcher sees only its own task, so make "
            "each one complete, in one or two sentences. If there are findings, only add tasks for important gaps."
            f"\n\nQuestion: {state['question']}\n\nFindings so far:\n{join(state['findings'])}"
        )
        tasks = plan.tasks[:MAX_TASKS]
        if not tasks:
            return Command(goto="report")
        for task in tasks:
            print(f"[lead, round {state['rounds'] + 1}] {task}")
        # 3. Each Send starts one copy of the subagent node with its own input.
        return Command(
            update={"rounds": state["rounds"] + 1},
            goto=[Send("subagent", {"task": task}) for task in tasks],
        )

    def subagent(state: SubagentInput) -> dict:
        answer = researcher.invoke(
            "Research this task on the web. Reply with the key facts in under 150 words, "
            f"and name your sources.\n\n{state['task']}"
        )
        print(f"[subagent done] {state['task'][:70]}...")
        return {"findings": [f"Task: {state['task']}\n{answer.text}"]}

    def report(state: State) -> dict:
        answer = llm.invoke(
            "Write a report of under 300 words that answers the question. Use only these "
            "findings, name the sources, and say what is still unclear."
            f"\n\nQuestion: {state['question']}\n\nFindings:\n{join(state['findings'])}"
        )
        return {"report": answer.text}

    graph = StateGraph(State)
    graph.add_node("lead", lead)
    graph.add_node("subagent", subagent)
    graph.add_node("report", report)
    graph.add_edge(START, "lead")
    # 4. Results go back to the lead, which can ask for more.
    graph.add_edge("subagent", "lead")
    graph.add_edge("report", END)
    return graph.compile()


def join(findings: list[str]) -> str:
    return "\n\n".join(findings) or "None yet."


def main() -> None:
    load_dotenv()
    question = " ".join(sys.argv[1:]) or "Should a small team choose Postgres or MongoDB in 2026?"
    graph = build_graph(ChatAnthropic(model="claude-opus-5-6", max_tokens=16000))
    result = graph.invoke({"question": question, "rounds": 0, "findings": []})
    print(f"\n{result['report']}")


if __name__ == "__main__":
    main()
