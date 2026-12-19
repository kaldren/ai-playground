# 004: Streaming

A chat you can actually use: the memory from lesson 3 in a loop, with answers
that appear as they are written.

```sh
uv run python 004-streaming/main.py
```

Try: "What time is it in Tokyo?", then "Write a short story about it."

## The ideas

**`.stream()` instead of `.invoke()`.** `invoke` gives you the finished result.
`stream` gives you pieces while the agent works. The agent itself is unchanged.

**Stream modes.** You choose what kind of pieces you want, and can combine them:

| Mode | You get | Good for |
|---|---|---|
| `messages` | The answer in small chunks of text | Showing text as it is written |
| `updates` | One item per finished step of the agent loop | Showing which tools ran |
| `custom` | Anything your own tool sends | Progress inside a slow tool |

With `version="v2"`, each chunk is a dict: `chunk["type"]` is the mode and
`chunk["data"]` is the content.

**Streaming isn't faster.** The total time is the same. What changes is how long
you stare at nothing.

**Thinking comes first.** For harder requests the model thinks before it writes,
and no text arrives during that time. The script prints `[thinking...]` so it
doesn't look stuck.

## Try it

1. Ask for a story and note the timing. Then add `effort="low"` to
   `ChatAnthropic(...)` and ask again. In one test run the first words came
   after 2 seconds instead of 12.
2. Remove `"updates"` from `stream_mode`. What disappears?
3. Make a tool report progress: call `get_stream_writer()` (from
   `langgraph.config`) inside it, add `"custom"` to `stream_mode`, and print
   those chunks.
