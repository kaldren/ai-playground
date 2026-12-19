# Learning LangChain

Numbered lessons, each adding one idea to the one before. They share one set of
dependencies, so there is a single `pyproject.toml` here.

| Lesson | What you learn |
|---|---|
| [001-basic-agent](001-basic-agent/) | Models, messages, and what `create_agent` gives you |
| [002-agent-tools](002-agent-tools/) | Giving the agent functions to call, and the agent loop |
| [003-memory](003-memory/) | Remembering a conversation with a checkpointer and threads |

## Setup

Copy `.env.example` in the repository root to `.env` and add your
`ANTHROPIC_API_KEY`. Then run any lesson from this directory:

```sh
uv run python 001-basic-agent/main.py
```
