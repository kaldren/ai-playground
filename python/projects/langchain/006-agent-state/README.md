# 006: Agent state

The agent state is the data passed between steps of an agent run. This example
adds a `user_name` field and uses it to personalize the system prompt.

```sh
uv run python 006-agent-state/main.py
uv run python 006-agent-state/main.py "Ada"
```

## The ideas

**Start with `AgentState`.** It already defines `messages` and the agent's
built-in fields. `GreetingState` extends it with `user_name`.

**Declare the schema once.** Passing `state_schema=GreetingState` tells
`create_agent` to accept and preserve the custom field.

**Read state in middleware.** `greeting_prompt` runs before each model call. It
reads `request.state` and adds the name to the system prompt.

**Input and output use the same state.** The initial `user_name` remains in the
result alongside the updated `messages`.

## Try it

1. Add a `tone` field and put it in the prompt.
2. Print `result` to see the complete state.
3. Change `GreetingState` to extend `AgentState`, add a required field, and run
   without that field. What changes?
