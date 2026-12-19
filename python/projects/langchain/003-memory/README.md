# 003: Memory

In lesson 1 you resent the earlier messages yourself. Here the agent does it for
you, and keeps separate conversations apart.

```sh
uv run python 003-memory/main.py
```

## The ideas

**Checkpointer.** Pass one to `create_agent` and it saves the conversation after
every step. On the next call it loads the saved messages and adds your new one.

**Thread.** The `thread_id` says which conversation a call belongs to. The same
id continues a conversation, and a new id starts an empty one. In a real app you
would use one id per chat.

```python
agent.invoke({"messages": [new_message]}, {"configurable": {"thread_id": "sam"}})
```

**The model still remembers nothing.** The checkpointer automates what you did by
hand in lesson 1: the whole history is sent on every model call. Watch the input
token count climb in the `sam` thread while `visitor` starts low.

**Tool calls are saved too.** The thread holds every message, including tool
requests and results, not only what the user sees.

**In memory means temporary.** `InMemorySaver` lives inside the running script, so
every run starts fresh. It is meant for learning and testing. Real apps use a
checkpointer backed by a database, with the same `create_agent` code.

## Try it

1. Change the last question's thread from `sam` to `visitor`. What happens?
2. Remove `checkpointer=InMemorySaver()` and run it. Which parts break?
3. Replace the fixed questions with a chat: loop over `input("> ")` and call
   `ask(agent, "me", text)` each time.
