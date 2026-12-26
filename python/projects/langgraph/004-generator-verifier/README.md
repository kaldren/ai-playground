# 004: Generator and verifier

One agent produces something and another checks it. If the check fails, the
feedback goes back for another attempt. Here the output is a Python function.

```mermaid
flowchart LR
    Generator --> Code --> Verifier -- pass --> Done
    Verifier -- feedback --> Generator
```

```sh
uv run python 004-generator-verifier/main.py
```

This runs generated code on your machine, in a separate process with a time
limit and no API keys. That is not a sandbox, so use one for real work.

## How it works

- **Running the checks decides pass or fail.** The model only turns failures into
  feedback, so it can't approve broken code.
- **The generator never sees the checks.** It learns two unstated house rules
  through feedback, which is why the first attempt usually fails.
- **A conditional edge makes the loop.** It ends on a pass or after
  `MAX_ATTEMPTS`, so it can't run forever.

## When to use it

Use it when "good" can be checked clearly, such as code that must pass tests or
text that must follow a set of rules.

Avoid it when the criteria are a matter of taste. The loop then costs more
without getting reliably better.
