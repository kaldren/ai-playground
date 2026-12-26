import sys
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


# 1. State: the data every node can read and update.
class State(TypedDict):
    order: str
    drink: str
    message: str


# 2. Nodes: plain functions that do the work. Each one receives the state and
#    returns only the fields it wants to change.
def take_order(state: State) -> dict:
    return {"order": state["order"].strip().lower()}


def make_coffee(state: State) -> dict:
    return {"drink": "hot coffee"}


def make_tea(state: State) -> dict:
    return {"drink": "green tea"}


def serve(state: State) -> dict:
    return {"message": f"Here is your {state['drink']}!"}


# 3. Router: looks at the state and returns the name of the next node.
#    It is not a node, so it doesn't change the state.
def choose_drink(state: State) -> Literal["make_coffee", "make_tea"]:
    if "tea" in state["order"]:
        return "make_tea"
    return "make_coffee"


def build_graph():
    builder = StateGraph(State)

    builder.add_node("take_order", take_order)
    builder.add_node("make_coffee", make_coffee)
    builder.add_node("make_tea", make_tea)
    builder.add_node("serve", serve)

    # 4. Normal edges always go to the same place. The conditional edge calls the
    #    router to pick one.
    builder.add_edge(START, "take_order")
    builder.add_conditional_edges("take_order", choose_drink)
    builder.add_edge("make_coffee", "serve")
    builder.add_edge("make_tea", "serve")
    builder.add_edge("serve", END)

    return builder.compile()


def main() -> None:
    order = " ".join(sys.argv[1:]) or "Coffee please"
    graph = build_graph()

    # 5. "updates" shows what each node returned. "values" shows the full state.
    for mode, data in graph.stream({"order": order}, stream_mode=["updates", "values"]):
        if mode == "updates":
            for node, update in data.items():
                print(f"[{node}] returned {update}")
        else:
            print(f"    state: {data}")


if __name__ == "__main__":
    main()
