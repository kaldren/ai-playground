# AI Playground

A playground for experimenting with AI-related projects in both Python and .NET.

## Structure

```
ai-playground/
├── dotnet/             # .NET projects
│   └── AIPlayground.slnx  # Solution file
└── python/
    ├── learn/          # Focused language and framework exercises
    └── projects/       # Standalone Python projects
```

- **dotnet/** — Contains the `AIPlayground` solution and any .NET projects/experiments.
- **python/learn/** — Contains small, topic-focused Python examples.
- **python/projects/** — Contains independently configured Python projects.

## Python projects

| Project | What it shows |
|---|---|
| [langchain](python/projects/langchain/) | Numbered lessons for learning LangChain step by step, using Claude |
| [langchain-basics](python/projects/langchain-basics/) | LangChain agent that calls Python tools, using Claude |
| [langgraph-basics](python/projects/langgraph-basics/) | LangGraph nodes and edges explained with a tiny graph, no model needed |
| [langgraph](python/projects/langgraph/) | Six multi-agent architectures in LangGraph, using Claude |
| [langgraph-postgres-store](python/projects/langgraph-postgres-store/) | LangGraph agents with long-term memory in PostgreSQL, in Docker with a UI |
| [langgraph-workflow](python/projects/langgraph-workflow/) | LangGraph write, review and revise loop, using Claude |
| [pydanticai-agent](python/projects/pydanticai-agent/) | PydanticAI agent with typed dependencies and output, using Claude |
| [agent-framework](python/projects/agent-framework/) | Basic Microsoft Agent Framework agent on Microsoft Foundry |
| [agent-observability](python/projects/agent-observability/) | Agent telemetry with Aspire Dashboard and Application Insights |
| [rag-chatbot](python/projects/rag-chatbot/) | Retrieval-augmented chatbot (scaffold only) |
| [mcp-server](python/projects/mcp-server/) | Empty placeholder |
| [multi-agent-system](python/projects/multi-agent-system/) | Empty placeholder |

## Adding a Python project

Each project has its own dependencies and lock file, so frameworks can't
conflict with each other.

```sh
cd python/projects
uv init --bare <name>
cd <name>
uv add <packages>
```

Add a short `README.md` that says what it shows and how to run it, then add a
row to the table above. Keep API keys in `.env`, which git ignores.
