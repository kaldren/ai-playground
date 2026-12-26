# 001: Sequential pipeline

Agents run in an order that is fixed in code. Each one does a single step and
passes its result on. Here they process an invoice.

```mermaid
flowchart LR
    Invoice --> Extract --> M[Match PO] --> Approve --> Done
    Extract --> F[Fraud check] --> Approve
```

```sh
uv run python 001-sequential-pipeline/main.py bad
uv run python 001-sequential-pipeline/main.py good
```

## How it works

- **Edges set the order.** No model chooses what happens next.
- **Independent steps run in parallel.** `extract` has two outgoing edges, so
  both checks start together. `approve` waits for both.
- **Each agent writes its own state key**, so parallel agents can't overwrite
  each other.
- **Code has the last word.** Even if the model approves, a failed check blocks
  the payment.

## When to use it

Use it when you know the steps upfront, such as invoice processing. It is the
cheapest pattern to run and the easiest to debug.

Avoid it when the next step depends on what an agent finds. A fixed order can't
adapt.
