# 005: Structured output

The agent reads a message and returns a typed `Event` object instead of text, so
the rest of your program can use it directly.

```sh
uv run python 005-structured-output/main.py
uv run python 005-structured-output/main.py "Standup with Ana on Friday at 9"
```

## The ideas

**Describe the shape.** `Event` is a Pydantic model: a class whose fields have
types. Pass it as `response_format=Event`. The model sees the field names, types
and descriptions, so clear ones give better results.

**Read `structured_response`.** The result still has `messages`, plus this new
key holding a real `Event`. LangChain has already checked it against the types.

**Tools still work.** To resolve "tomorrow", the agent calls `now` first and fills
in the event afterwards. It is the same loop as lesson 2 with a typed ending.

**Right shape doesn't mean right answer.** The types guarantee that `start` is a
date or `None`, not that it is the correct date.

**Leave a way to say "nothing here".** The model must fill in the schema even when
it doesn't fit. `start` can be `None`, so a missing time works well. Nothing lets
it say "this isn't an event", so "I like turtles" still returns an `Event`.

## Try it

1. Run it with "I like turtles". Then add an `is_event: bool` field and use it to
   skip messages like that.
2. Remove `| None` from `start` and run it again. What does the budget message get?
3. Return several events: make a class with `events: list[Event]` and pass that as
   `response_format`.
