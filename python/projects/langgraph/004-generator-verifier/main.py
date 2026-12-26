import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

MAX_ATTEMPTS = 4

TASK = "Write a Python function slugify(title: str) -> str that makes a URL slug from a title."

# Only the verifier sees these. The last two are house rules that the task
# doesn't mention, so the first attempt nearly always fails.
CHECKS = """
from solution import slugify

cases = {
    "Hello World": "hello-world",
    "  Many   spaces  ": "many-spaces",
    "Café Zürich": "cafe-zurich",
    "Salt & Pepper": "salt-and-pepper",
    "C++ Tips": "c-plus-plus-tips",
}
failed = 0
for title, expected in cases.items():
    actual = slugify(title)
    if actual != expected:
        failed += 1
        print(f"slugify({title!r}) returned {actual!r}, expected {expected!r}")
raise SystemExit(1 if failed else 0)
"""


class Solution(BaseModel):
    code: str = Field(description="A complete Python module. Standard library only.")


class State(TypedDict):
    code: str
    feedback: str
    passed: bool
    attempts: int


def run_checks(code: str) -> tuple[bool, str]:
    """Run the checks on the code in a separate process. This is not a sandbox."""
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "solution.py").write_text(code, encoding="utf-8")
        Path(folder, "checks.py").write_text(CHECKS, encoding="utf-8")
        try:
            result = subprocess.run(
                [sys.executable, "checks.py"],
                cwd=folder,
                env={},  # keeps your API keys away from the generated code
                capture_output=True,
                text=True,
                timeout=10,
                check=False,  # a failed check is a normal result here
            )
        except subprocess.TimeoutExpired:
            return False, "The code took longer than 10 seconds."
    return result.returncode == 0, result.stdout + result.stderr


def build_graph(llm: ChatAnthropic):
    coder = llm.with_structured_output(Solution, method="json_schema")

    def generator(state: State) -> dict:
        prompt = TASK
        if state["feedback"]:
            prompt += f"\n\nYour last attempt:\n{state['code']}\n\nFeedback:\n{state['feedback']}"
        attempt = state["attempts"] + 1
        code = coder.invoke(prompt).code
        print(f"\n=== Attempt {attempt} ===\n{code}")
        return {"code": code, "attempts": attempt}

    # Running the checks decides pass or fail. The model only explains failures.
    def verifier(state: State) -> dict:
        passed, output = run_checks(state["code"])
        if passed:
            print("\n[verifier] pass")
            return {"passed": True, "feedback": ""}
        feedback = llm.invoke(
            "You review code. Explain in a few short bullet points which general rules it "
            "breaks, judging by the failed checks. Don't write the code."
            f"\n\nCode:\n{state['code']}\n\nFailed checks:\n{output}"
        ).text
        print(f"\n[verifier] fail\n{output}\n[feedback]\n{feedback}")
        return {"passed": False, "feedback": feedback}

    def next_step(state: State) -> Literal["generator", "__end__"]:
        if state["passed"] or state["attempts"] >= MAX_ATTEMPTS:
            return END
        return "generator"

    graph = StateGraph(State)
    graph.add_node("generator", generator)
    graph.add_node("verifier", verifier)
    graph.add_edge(START, "generator")
    graph.add_edge("generator", "verifier")
    graph.add_conditional_edges("verifier", next_step)
    return graph.compile()


def main() -> None:
    load_dotenv()
    graph = build_graph(ChatAnthropic(model="claude-opus-5-6", max_tokens=16000))
    result = graph.invoke({"code": "", "feedback": "", "passed": False, "attempts": 0})
    outcome = "Passed" if result["passed"] else "Gave up"
    print(f"\n{outcome} after {result['attempts']} attempt(s).")


if __name__ == "__main__":
    main()
