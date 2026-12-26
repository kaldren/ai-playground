# LangGraph basics: nodes and edges

A tiny drink-order graph that shows how nodes and edges work. It uses no AI model,
so it is free to run and needs no API key.

```mermaid
flowchart LR
    START --> take_order
    take_order -. coffee .-> make_coffee --> serve
    take_order -. tea .-> make_tea --> serve
    serve --> END
```

Run from this directory:

```sh
uv run python main.py "Coffee please"
uv run python main.py "Tea please"
```

## The ideas

- **State** is the data the nodes share.
- **A node** is a function that does work. It reads the state and returns only the
  fields it changes. LangGraph merges them into the state.
- **A normal edge** always goes to the same next node.
- **A conditional edge** calls a router function, which reads the state and returns
  the name of the next node.
- **`START` and `END`** mark where the graph begins and stops.

## Try it

1. Add a `make_juice` node. You need the node, a new route in `choose_drink`, and
   an edge to `serve`.
2. Delete the edge from `make_tea` to `serve`, then order tea. What is missing from
   the final state?
3. Add an `add_sugar` node between `make_tea` and `serve`, so only tea gets sugar.

Next, [langgraph-workflow](../langgraph-workflow/) puts Claude inside the nodes and
uses a conditional edge to make a loop.
