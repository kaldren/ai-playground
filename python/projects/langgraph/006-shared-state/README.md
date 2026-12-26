# 006: Shared state

Agents work from one task board. Each takes a card, does it, posts the result and
takes the next. Here four agents migrate a small Python 2 project to Python 3.

```mermaid
flowchart LR
    Ann & Bob <--> Board[Task board: todo, doing, done]
    Board <--> Cat & Dan
```

```sh
uv run python 006-shared-state/main.py
```

## How it works

- **Nobody assigns work.** A free agent takes the next card that is ready, so
  adding agents only means adding names to `WORKERS`.
- **Agents share results through the board.** `tax.py` imports `config.py`, so its
  card waits, and its agent then reads the new function names from the board.
- **A lock protects each claim**, so two agents can't take the same card.
- **The board is a Python object, not graph state.** LangGraph merges state only
  after parallel nodes finish a step, so two agents could claim the same card.
  With several machines, use a database instead.

## When to use it

Use it to scale to many agents on a long list of similar tasks, such as a large
codebase migration.

Avoid it for a handful of tasks, where an orchestrator is simpler. No agent sees
the whole picture, so check the combined result at the end.
