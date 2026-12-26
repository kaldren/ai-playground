# LangGraph agents with a PostgreSQL store

Two agents share long-term memory that lives in PostgreSQL. Tell one chat something
about yourself, delete the containers, start them again, and the agents still know it.

```mermaid
flowchart LR
    ui[Streamlit UI] --> assistant
    subgraph app container
        ui
        assistant --> memory_keeper
    end
    subgraph db container
        store[(store table)]
    end
    store -- reads facts --> assistant
    memory_keeper -- writes facts --> store
```

- **assistant** reads what is saved about the user, then answers.
- **memory_keeper** picks out new facts from the chat and saves them.

The graph is in [agents.py](agents.py), the UI in [app.py](app.py). The reasons for
this setup are in [STACK.md](STACK.md).

## Run

You need Docker, and `ANTHROPIC_API_KEY` in the `.env` file at the repository root.
Each message makes two calls to Claude. From this directory:

```sh
docker compose up -d --build
```

Open http://localhost:8501. The chat is on the left and the real database rows are on
the right.

## See it persist

1. As alice, send `Hi! I'm Alice, I live in Sofia and I'm vegetarian.` New rows appear.
2. Delete both containers and start new ones:

   ```sh
   docker compose down
   docker compose up -d
   ```

3. Reload the page. The chat is empty, but the rows are still there. Ask
   `Suggest a dinner for me tonight.` and the answer should be vegetarian.

You can also look at the table without the UI:

```sh
docker compose exec db psql -U agents -c "SELECT prefix, key, value, updated_at FROM store"
```

Or connect a database tool to `localhost:5433`, with `agents` as the user, password
and database.

## The ideas

- **The store** holds facts that outlive a chat. Compiling the graph with
  `store=PostgresStore(...)` gives every node `runtime.store`.
- **A namespace** works like a folder. `("memories", "alice")` becomes the `prefix`
  column `memories.alice`.
- **A key** names one fact. Saving to the same key again replaces the row.
- **The volume** `pgdata` holds the database files, so they outlive the container.

The chat messages are not in PostgreSQL. Saving those is the job of a checkpointer,
which is a separate LangGraph feature.

## Try it

Guess the result before you run each one.

1. Say `I just moved to Plovdiv.` as alice. Do you get a new row, or does an old one
   change? Compare `created_at` and `updated_at`.
2. Switch to bob and ask `Where do I live?` Then find the line in `agents.py` that
   decides the answer.
3. In `app.py`, pass `InMemoryStore()` (from `langgraph.store.memory`) to `build_graph`
   instead of `store`, and run `docker compose up -d --build`. What does the agent know after
   `docker compose restart app`, and what does the table show?

## Stop

```sh
docker compose down      # keeps the memories
docker compose down -v   # deletes them too
```
