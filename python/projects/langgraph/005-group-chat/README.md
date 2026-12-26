# 005: Group chat

Several agents debate in one shared chat while a manager picks who speaks next.
Here an architect, a critic and a tester review a system design.

```mermaid
flowchart LR
    Manager -- next --> Architect & Critic & Tester
    Architect & Critic & Tester --> Chat[Shared chat]
    Chat --> Manager
```

```sh
uv run python 005-group-chat/main.py "Design a rate limiter for our public API"
```

## How it works

- **Everyone reads the same chat.** It is a list in the graph state that only
  grows, so each agent can react to what the others said.
- **The manager only routes.** It returns the next speaker, or `finish` when the
  main objections are answered.
- **The roles create the debate.** All agents use the same model and differ only
  in their prompt.
- **`MAX_TURNS` limits the debate**, because agents can go on politely forever.

## When to use it

Use it for decisions that benefit from debate, such as a system design review.

Avoid it for work that simply needs doing. Agents speak one at a time and reread
the whole chat every turn, so it is slow and the cost grows with each message.
