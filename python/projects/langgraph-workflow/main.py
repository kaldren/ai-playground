import sys
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

MAX_DRAFTS = 3


class Review(BaseModel):
    approved: bool
    feedback: str = Field(description="What to fix. Empty when approved.")


class State(TypedDict):
    topic: str
    draft: str
    feedback: str
    approved: bool
    drafts: int


def build_graph(llm: ChatAnthropic):
    # json_schema uses Claude's structured outputs. The function_calling method
    # forces a tool call, which Claude Opus 5.5 rejects.
    reviewer = llm.with_structured_output(Review, method="json_schema")

    def write(state: State) -> dict:
        prompt = f"Explain this in two or three sentences for a beginner: {state['topic']}"
        if state["feedback"]:
            prompt += f"\n\nPrevious draft:\n{state['draft']}\n\nFix this:\n{state['feedback']}"
        return {"draft": llm.invoke(prompt).text, "drafts": state["drafts"] + 1}

    def review(state: State) -> dict:
        result = reviewer.invoke(
            "Review this explanation for a beginner. Approve it only if it is correct, "
            f"free of jargon, and has an example.\n\n{state['draft']}"
        )
        print(f"[review {state['drafts']}] approved={result.approved} {result.feedback}")
        return {"approved": result.approved, "feedback": result.feedback}

    def next_step(state: State) -> Literal["write", "__end__"]:
        if state["approved"] or state["drafts"] >= MAX_DRAFTS:
            return END
        return "write"

    graph = StateGraph(State)
    graph.add_node("write", write)
    graph.add_node("review", review)
    graph.add_edge(START, "write")
    graph.add_edge("write", "review")
    graph.add_conditional_edges("review", next_step)
    return graph.compile()


def main() -> None:
    load_dotenv()

    graph = build_graph(ChatAnthropic(model="claude-opus-5-5", max_tokens=16000))
    topic = " ".join(sys.argv[1:]) or "vector embeddings"
    result = graph.invoke(
        {"topic": topic, "draft": "", "feedback": "", "approved": False, "drafts": 0}
    )
    print(f"\n{result['draft']}")


if __name__ == "__main__":
    main()
