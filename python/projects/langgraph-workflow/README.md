# LangGraph workflow

A graph with a loop. One node writes a short explanation, a second node reviews
it, and a conditional edge sends it back for a rewrite until it is approved or
reaches three drafts.

Unlike the [LangChain agent](../langchain-basics/), the code decides the order
of the steps, not the model.

Copy `.env.example` in the repository root to `.env` and add your
`ANTHROPIC_API_KEY`. Then run from this directory:

```sh
uv run python main.py "vector embeddings"
```
