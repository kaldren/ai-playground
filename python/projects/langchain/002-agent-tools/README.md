# 002: Agent tools

The lesson 1 agent, plus two Python functions it can call. This is where the
agent loop appears.

```sh
uv run python 002-agent-tools/main.py
uv run python 002-agent-tools/main.py "What time is it for Kenji and for Ana?"
```

## The ideas

**Tool.** `@tool` turns a Python function into something the model can ask for.
The model never sees the code. It sees the name, the docstring and the typed
arguments, so a vague docstring gives you an agent that picks the wrong tool.

**The model asks, your code runs.** Claude can't execute anything. It replies
with a request such as `current_time({'timezone': 'Europe/Sofia'})`, LangChain
runs your function, and the result goes back as a `tool` message.

**The loop.** `create_agent` repeats this until the model answers without asking
for a tool:

```
human question -> model -> tool request -> tool result -> model -> ... -> answer
```

"Is now a good time to call Maria?" takes three model calls: one to ask where
Maria is, one to ask the time there, and one to answer. Nothing in the code sets
that order. The model works it out from the question and the results.

**Errors are messages too.** The tools return "No colleague called Bob" instead
of raising an exception, so the model can read it and respond sensibly.

## Try it

1. Ask "What is 2 + 2?". Does it use a tool?
2. Ask about two people at once, and count how many tools it asks for per turn.
3. Change the `current_time` docstring to "Does something." and run it again.
4. Add your own tool, such as `days_until(date: str)`, and ask a question that
   needs it.
