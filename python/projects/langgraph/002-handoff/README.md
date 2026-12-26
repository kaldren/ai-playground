# 002: Handoff

One agent talks to the user at a time. When another specialist fits better, the
current agent passes the whole conversation over. Here it is airline support.

```mermaid
flowchart LR
    Triage -- handoff --> Billing -- handoff --> Refund
    User <--> Billing
```

```sh
uv run python 002-handoff/main.py
```

Try these messages in order:

1. `Hi, I have a question about a payment for booking SOF123`
2. `Why are there two charges?`
3. `I want the extra one back`

## How it works

- **A handoff is a tool.** It returns a `Command` that jumps to another node and
  sets `active_agent`.
- **The active agent keeps the chat.** The checkpointer saves `active_agent`, so
  your next message skips triage.
- **Thinking stays behind.** Claude's thinking blocks only work with the prompt and
  tools that produced them, so the handoff removes them.
- **Each agent has only its own tools.** Billing has no refund tool, so it has to
  hand off.

## When to use it

Use it for chats that need specialists, where each one talks to the user
directly.

Avoid it when several agents should work at the same time. Only one is active
here, and agents can bounce a user around if their roles overlap.
