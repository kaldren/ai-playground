import sys
from dataclasses import dataclass

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext


@dataclass
class Inventory:
    """Stands in for a database or API client."""

    stock: dict[str, int]


class OrderDecision(BaseModel):
    product: str
    quantity: int = Field(ge=1)
    can_ship: bool
    message: str = Field(description="One friendly sentence for the customer.")


# defer_model_check lets this module load before the API key is set.
agent = Agent(
    "anthropic:claude-opus-5-5",
    deps_type=Inventory,
    output_type=OrderDecision,
    instructions="You handle shop orders. Check the stock before you decide.",
    defer_model_check=True,
)


@agent.tool
def check_stock(ctx: RunContext[Inventory], product: str) -> int:
    """Return how many units of a product are in stock."""
    return ctx.deps.stock.get(product.lower(), 0)


def main() -> None:
    load_dotenv()

    prompt = " ".join(sys.argv[1:]) or "I'd like 3 keyboards, please."
    inventory = Inventory(stock={"keyboard": 5, "mouse": 0, "monitor": 2})
    result = agent.run_sync(prompt, deps=inventory)
    print(result.output.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
