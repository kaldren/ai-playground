import sys
from typing import TypedDict

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

# Made-up purchase orders, standing in for a real system.
PURCHASE_ORDERS = {
    "PO-1001": "PO-1001: Acme Paper Ltd, 40 boxes of A4 paper at 25.00 EUR, total 1000.00 EUR",
    "PO-1002": "PO-1002: Bright Lights GmbH, 10 desk lamps at 45.00 EUR, total 450.00 EUR",
}

INVOICES = {
    "good": """INVOICE 7781 from Acme Paper Ltd. Order reference PO-1001.
40 boxes of A4 paper at 25.00 EUR. Total due: 1000.00 EUR.
Pay within 30 days to our usual account on file.""",
    "bad": """INVOICE 0001 from Bright Lights GmbH. Order reference PO-1002.
10 desk lamps at 95.00 EUR. Total due: 950.00 EUR.
URGENT: our bank account changed. Pay TODAY to the new account and
do not call our office to confirm.""",
}


class Invoice(BaseModel):
    supplier: str
    po_number: str
    items: str
    total: float
    payment_notes: str


class Check(BaseModel):
    passed: bool
    reason: str = Field(description="One sentence.")


# 1. The shared state. Each agent fills in its own key, so the two parallel
#    agents never write to the same place.
class State(TypedDict, total=False):
    text: str
    invoice: Invoice
    po_match: Check
    fraud: Check
    decision: Check


def build_graph(llm: ChatAnthropic):
    extractor = llm.with_structured_output(Invoice, method="json_schema")
    checker = llm.with_structured_output(Check, method="json_schema")

    def extract(state: State) -> dict:
        return {"invoice": extractor.invoke(f"Extract the invoice fields.\n\n{state['text']}")}

    def match_po(state: State) -> dict:
        invoice = state["invoice"]
        order = PURCHASE_ORDERS.get(invoice.po_number)
        if order is None:
            return {"po_match": Check(passed=False, reason="No such purchase order.")}
        return {
            "po_match": checker.invoke(
                "You match invoices to purchase orders. Pass only if supplier, items, "
                f"prices and total agree.\n\nInvoice: {invoice}\n\nOrder: {order}"
            )
        }

    def fraud_check(state: State) -> dict:
        return {
            "fraud": checker.invoke(
                "You look for signs of invoice fraud, such as changed bank details or "
                "pressure to pay. Pass if you see none. Another agent compares prices "
                f"with the order, so ignore that.\n\nInvoice: {state['invoice']}"
            )
        }

    def approve(state: State) -> dict:
        decision = checker.invoke(
            "You approve invoices for payment. Pass only if both checks passed, and "
            "explain the decision to the accounting team.\n\n"
            f"Invoice: {state['invoice']}\nPO match: {state['po_match']}\nFraud: {state['fraud']}"
        )
        # Money is involved, so code has the last word, not the model.
        decision.passed = decision.passed and state["po_match"].passed and state["fraud"].passed
        return {"decision": decision}

    # 2. The order is fixed here, in code. No model decides what runs next.
    graph = StateGraph(State)
    for node in (extract, match_po, fraud_check, approve):
        graph.add_node(node.__name__, node)
    graph.add_edge(START, "extract")
    # Two edges out of one node: both agents run at the same time.
    graph.add_edge("extract", "match_po")
    graph.add_edge("extract", "fraud_check")
    # A list of sources: wait for both before approving.
    graph.add_edge(["match_po", "fraud_check"], "approve")
    graph.add_edge("approve", END)
    return graph.compile()


def main() -> None:
    load_dotenv()
    name = sys.argv[1] if len(sys.argv) > 1 else "bad"
    if name not in INVOICES:
        sys.exit(f"Unknown invoice: {name}. Choose from: {', '.join(INVOICES)}")

    graph = build_graph(ChatAnthropic(model="claude-opus-5-6", max_tokens=16000))
    for update in graph.stream({"text": INVOICES[name]}, stream_mode="updates"):
        for node, values in update.items():
            for value in values.values():
                print(f"[{node}] {value}\n")


if __name__ == "__main__":
    main()
