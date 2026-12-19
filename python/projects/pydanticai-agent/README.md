# PydanticAI agent

An agent that returns a validated Pydantic object instead of free text. It also
shows dependency injection: the tool reads stock from an `Inventory` passed in
at run time, so you can swap in a real database later.

Copy `.env.example` in the repository root to `.env` and add your
`ANTHROPIC_API_KEY`. Then run from this directory:

```sh
uv run python main.py "I'd like 3 keyboards, please."
```
