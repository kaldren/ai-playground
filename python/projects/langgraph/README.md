# Multi-agent architectures in LangGraph

Six ways to make agents work together, each in its own folder with a runnable
`main.py` and a short README. They share one set of dependencies.

| Pattern | When to use it | Example here |
|---|---|---|
| [001-sequential-pipeline](001-sequential-pipeline/) | Steps known upfront | Invoice processing |
| [002-handoff](002-handoff/) | Chat needing specialists | Airline support chat |
| [003-orchestrator-subagents](003-orchestrator-subagents/) | Default starting point | Research report |
| [004-generator-verifier](004-generator-verifier/) | Clear pass criteria | Code that passes checks |
| [005-group-chat](005-group-chat/) | Decisions that need debate | System design review |
| [006-shared-state](006-shared-state/) | Scale to many agents | Codebase migration |

The main difference is who decides what happens next: your code (001, 004), the
agent talking to the user (002), a lead or manager (003, 005), or each agent for
itself (006).

## Setup

Copy `.env.example` in the repository root to `.env` and add your
`ANTHROPIC_API_KEY`. Then run any pattern from this directory:

```sh
uv run python 001-sequential-pipeline/main.py
```

Every run makes several calls to Claude, so it costs more than a single agent.
