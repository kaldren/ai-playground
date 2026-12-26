# 003: Orchestrator and subagents

A lead agent splits a question into tasks, gives each one to a subagent, and
combines the answers. Here it writes a short research report.

```mermaid
flowchart LR
    Lead <--> A[Subagent]
    Lead <--> B[Subagent]
    Lead <--> C[Subagent]
    Lead --> Report
```

```sh
uv run python 003-orchestrator-subagents/main.py "Is remote work declining?"
```

The subagents use Anthropic's web search, which is billed per search.

## How it works

- **The lead plans at run time.** `Send` starts one subagent per task, so the
  number of subagents depends on the question.
- **Subagents have a clean context.** Each sees only its own task, not the
  question or the other subagents.
- **A reducer collects the results.** `operator.add` joins the findings of
  subagents that finish together.
- **The lead checks the findings** and can start a second round to fill gaps.

## When to use it

This is the default starting point. Use it when work splits into independent
parts, such as deep research.

Avoid it when the parts depend on each other, since subagents can't talk to one
another. It also uses many more tokens than a single agent.
