import ast
import threading
from dataclasses import dataclass, field
from typing import TypedDict

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langgraph.graph import START, StateGraph
from langgraph.runtime import Runtime
from langgraph.types import Send
from pydantic import BaseModel, Field

WORKERS = ["ann", "bob", "cat", "dan"]


@dataclass
class Card:
    file: str
    old_code: str
    needs: list[str] = field(default_factory=list)  # files that must be done first
    status: str = "todo"
    new_code: str = ""


# 1. The task board. The lock makes sure two agents never take the same card.
class Board:
    def __init__(self, cards: list[Card]) -> None:
        self.cards = {card.file: card for card in cards}
        self.changed = threading.Condition()

    def claim(self, worker: str) -> Card | None:
        """Take a card that is ready, waiting if needed. None means all are done."""
        with self.changed:
            while True:
                if all(card.status == "done" for card in self.cards.values()):
                    return None
                for card in self.cards.values():
                    if card.status == "todo" and self.is_ready(card):
                        self.move(card, "doing", worker)
                        return card
                self.changed.wait()

    def finish(self, card: Card, new_code: str, worker: str) -> None:
        with self.changed:
            card.new_code = new_code
            self.move(card, "done", worker)

    def give_back(self, card: Card, worker: str) -> None:
        with self.changed:
            self.move(card, "todo", worker)

    def is_ready(self, card: Card) -> bool:
        return all(self.cards[name].status == "done" for name in card.needs)

    def move(self, card: Card, status: str, worker: str) -> None:
        card.status = status
        columns = {"todo": [], "doing": [], "done": []}
        for c in self.cards.values():
            columns[c.status].append(c.file)
        print(f"[{worker}] {card.file} -> {status:<5} | {columns}", flush=True)
        self.changed.notify_all()


class Migrated(BaseModel):
    code: str = Field(description="The full migrated file.")


class WorkerInput(TypedDict):
    worker: str


def build_graph(llm: ChatAnthropic):
    migrator = llm.with_structured_output(Migrated, method="json_schema")

    # 2. Every agent runs the same loop: take a card, do it, take the next one.
    #    Nobody assigns work, and agents never talk to each other directly.
    def worker(state: WorkerInput, runtime: Runtime[Board]) -> dict:
        board, name = runtime.context, state["worker"]
        while card := board.claim(name):
            try:
                # 3. The board is also how agents share results. This file's
                #    imports were renamed by whichever agent migrated them.
                imports = "\n\n".join(
                    f"# {file}\n{board.cards[file].new_code}" for file in card.needs
                )
                new_code = migrator.invoke(
                    "Migrate this file from Python 2 to Python 3. Rename its camelCase "
                    "functions to snake_case and add type hints. Change nothing else."
                    f"\n\nFile {card.file}:\n{card.old_code}"
                    f"\n\nAlready migrated files that it imports:\n{imports or 'None'}"
                ).code
                ast.parse(new_code)  # raises if it isn't valid Python 3
            except Exception:
                # Put the card back, or the others would wait for it forever.
                board.give_back(card, name)
                raise
            board.finish(card, new_code, name)
        return {}

    graph = StateGraph(WorkerInput, context_schema=Board)
    graph.add_node("worker", worker)
    graph.add_conditional_edges(
        START, lambda _: [Send("worker", {"worker": name}) for name in WORKERS], ["worker"]
    )
    return graph.compile()


def legacy_project() -> list[Card]:
    return [
        Card(
            "config.py",
            "def getSetting(name):\n"
            "    settings = {'currency': u'EUR', 'rate': 20}\n"
            "    if settings.has_key(name):\n"
            "        return settings[name]\n"
            "    raise KeyError, name\n",
        ),
        Card(
            "text.py", "def padRight(s, width):\n    return unicode(s) + u' ' * (width - len(s))\n"
        ),
        Card(
            "dates.py",
            "def isLeapYear(y):\n    return y % 4 == 0 and (y % 100 <> 0 or y % 400 == 0)\n",
        ),
        Card(
            "tax.py",
            "from config import getSetting\n\n"
            "def addTax(amount):\n"
            "    return amount + amount * getSetting('rate') / 100.0\n",
            needs=["config.py"],
        ),
        Card(
            "invoice.py",
            "from config import getSetting\nfrom tax import addTax\nfrom text import padRight\n\n"
            "def printInvoice(items):\n"
            "    for name, price in items.iteritems():\n"
            "        print padRight(name, 10), addTax(price), getSetting('currency')\n",
            needs=["config.py", "tax.py", "text.py"],
        ),
        Card(
            "main.py",
            "from dates import isLeapYear\nfrom invoice import printInvoice\n\n"
            "printInvoice({'pen': 2, 'book': 10})\n"
            "print 'Leap year:', isLeapYear(2028)\n",
            needs=["dates.py", "invoice.py"],
        ),
    ]


def main() -> None:
    load_dotenv()
    board = Board(legacy_project())
    graph = build_graph(ChatAnthropic(model="claude-opus-5-6", max_tokens=16000))
    graph.invoke({"worker": ""}, context=board)

    for card in board.cards.values():
        print(f"\n=== {card.file} ===\n{card.new_code}")


if __name__ == "__main__":
    main()
