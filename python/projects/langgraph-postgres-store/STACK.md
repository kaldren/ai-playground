# Why this stack

**Question this demo answers:** can agents keep what they learn about a user in a
plain PostgreSQL database, so it survives restarts and new chats?

## One message, step by step

1. The UI sends the chat so far to the graph, with the user's ID as context.
2. `assistant` loads that user's rows from `store`, adds them to its prompt and answers.
3. `memory_keeper` compares the chat with the saved rows and returns new or changed
   facts as structured output. The code writes each one to `store`.
4. The UI reads the table with plain SQL and shows it.

The order is fixed, so this is a workflow with two model-backed steps. Neither
agent chooses its own tools.

## Choices

| Component | Role | Why | Alternative |
|---|---|---|---|
| [LangGraph store](https://docs.langchain.com/oss/python/langgraph/stores) | Memory shared by all chats | Built in, and swapping the backend is one line | Your own tables, if you need a strict schema |
| PostgreSQL 18 | Keeps the facts | Easy to inspect with SQL, and many teams already run it | Redis or MongoDB stores |
| Separate `memory_keeper` | Decides what to save | Saving is always attempted, and easy to follow | A save tool on the assistant: fewer calls, but it may forget to use it |
| Streamlit | Chat and table view | Whole UI in one Python file | A web frontend with an API, for real users |
| Docker Compose | Runs both containers | One command, and a volume for the data | Managed PostgreSQL |

The agents and UI share one container because Streamlit calls the graph directly.
Split them when something else also needs to call the agents.

## What it showed

Checked by hand on 2026-12-26:

- Facts were still in the table after both containers were deleted and recreated, and
  a new chat used them.
- A changed fact (Sofia to Plovdiv) updated its row instead of adding a second one.
  The model picks the key, so this is likely but not guaranteed.
- A second user did not get the first user's facts.

## Before real use

- **Login:** anyone can pick any user here. The user ID must come from a real login.
- **Privacy:** users need a way to see and delete what is saved about them.
- **Growth:** every saved fact goes into the prompt, up to 100. With more, use the
  store's semantic search, which needs an embedding model and pgvector.
- **Secrets:** the database password is a demo value in the compose file.
