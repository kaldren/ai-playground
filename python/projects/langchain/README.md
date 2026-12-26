# Learning LangChain

Numbered lessons, each adding one idea to the one before. They share one set of
dependencies, so there is a single `pyproject.toml` here.

| Lesson | What you learn |
|---|---|
| [001-basic-agent](001-basic-agent/) | Models, messages, and what `create_agent` gives you |
| [001-basic-agent-anthropic](001-basic-agent-anthropic/) | Anthropic-specific basic agent example |
| [002-agent-tools](002-agent-tools/) | Giving the agent functions to call, and the agent loop |
| [003-memory](003-memory/) | Remembering a conversation with a checkpointer and threads |
| [004-streaming](004-streaming/) | Showing answers and tool calls as they happen, in a real chat |
| [005-structured-output](005-structured-output/) | Getting a typed Python object back instead of text |
| [006-agent-state](006-agent-state/) | Adding custom data to an agent's state |
| [007-basic-guardrails](007-basic-guardrails/) | Blocking unwanted input and redacting sensitive data |

## What comes next

The order follows the [LangChain docs](https://docs.langchain.com/oss/python/langchain/overview),
adjusted so each lesson builds on the one before.

| Lesson | Topic |
|---|---|
| 008 | Runtime context: give tools the current user and other private data |
| 009 | Middleware: change what happens around each model and tool call |
| 010 | Human in the loop: approve risky tool calls before they run |
| 011 | Context: summarize long chats |
| 012 | Long-term memory: remember facts across conversations |
| 013 | Retrieval (RAG): answer questions from your own documents |
| 014 | MCP: use tools from external servers |
| 015 | Multi-agent: split work between specialized agents |
| 016 | Deep Agents: LangChain's ready-made agent with planning, files and subagents |
| 017 | Tracing and evaluation: see what an agent did and measure how well |

## Setup

Copy `.env.example` in the repository root to `.env` and add your
`ANTHROPIC_API_KEY`. Then run any lesson from this directory:

```sh
uv run python 001-basic-agent/main.py
uv run python 001-basic-agent-anthropic/main.py
```

To connect the basic agent to the MCP server, start `001-basic-mcp` first:

```sh
cd ../mcp-server
uv run python 001-basic-mcp/main.py
```

Then run the agent from the LangChain directory:

```sh
cd ../langchain
uv run python 001-basic-agent/main.py "Add 17 and 25"
```
