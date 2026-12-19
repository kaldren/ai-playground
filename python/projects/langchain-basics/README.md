# LangChain basics

A LangChain agent with two plain Python functions as tools. `create_agent` runs
the loop: Claude picks a tool, LangChain calls it, and the result goes back to
Claude until it has an answer.

Copy `.env.example` in the repository root to `.env` and add your
`ANTHROPIC_API_KEY`. Then run from this directory:

```sh
uv run python main.py "What time is it in Sofia and in Tokyo?"
```
