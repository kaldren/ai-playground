# 001: Basic agent (Anthropic)

The smallest possible agent: a model and a system prompt, with no tools.

```sh
uv run python 001-basic-agent-anthropic/main.py
uv run python 001-basic-agent-anthropic/main.py "Explain recursion"
```

## The ideas

**Model.** `ChatAnthropic` is LangChain's wrapper around the Claude API. Other
providers have their own wrapper with the same methods, so you can swap models
without rewriting the rest.

**Messages.** A conversation is a list of messages, each with a type:

| Type | Who wrote it |
|---|---|
| `system` | You, the developer: standing instructions |
| `human` | The user |
| `ai` | The model |
| `tool` | A tool's result (lesson 002) |

**Agent.** `create_agent` returns something you run with `.invoke()`. You pass in
messages, and get back the same list with the new ones added. The system prompt
is sent on every model call but isn't part of the returned list.

**No memory.** Each `.invoke()` starts from nothing. The script asks "What did I
just ask you?" twice: once alone, and once with the earlier messages included.
Only the second can be answered.

## Is this really an agent?

Barely. An agent is a model running in a loop: it asks for a tool, sees the
result, and decides what to do next. With no tools the loop ends after one model
call, so this does the same job as calling the model directly. Lesson 002 adds
tools, and the loop starts to matter.

## Try it

1. Change `system_prompt` to make it answer like a pirate.
2. Replace `show(...)` in step 3 with `print(result)` and look at the raw
   result. Find the token counts in `usage_metadata`.
3. Call `model.invoke("Hello")` directly. What comes back, compared with the agent?
