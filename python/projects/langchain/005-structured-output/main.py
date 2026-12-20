import sys
from datetime import datetime
from typing import Literal

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_anthropic import ChatAnthropic
from pydantic import BaseModel, Field


# 1. The shape you want back. The model sees the field names, types and
#    descriptions, so they work like the docstring of a tool.
class Event(BaseModel):
    """A calendar event found in a message."""

    title: str = Field(description="Short title, without the date or the people")
    start: datetime | None = Field(description="Start time, or null if not stated")
    people: list[str] = Field(description="Names of the other people involved")
    kind: Literal["work", "personal"]


@tool
def now() -> str:
    """Return the current local date and time. Use it to resolve words like 'tomorrow'."""
    return datetime.now().strftime("%A %Y-%m-%d %H:%M")


MESSAGES = [
    "Dinner with Maria and Kenji tomorrow at 7pm, can't wait!",
    "We need to go over the budget with Ana at some point.",
]


def main() -> None:
    load_dotenv()

    # 2. response_format is the only new argument. Tools still work as before.
    agent = create_agent(
        model=ChatAnthropic(model="claude-opus-5-5", max_tokens=16000),
        tools=[now],
        system_prompt="Extract the calendar event from the user's message. Never guess.",
        response_format=Event,
    )

    for text in [" ".join(sys.argv[1:])] if sys.argv[1:] else MESSAGES:
        result = agent.invoke({"messages": [{"role": "user", "content": text}]})

        # 3. The answer is under its own key, and it is a real Event object.
        event: Event = result["structured_response"]
        print(f"\n> {text}")
        print(repr(event))

        # 4. So ordinary Python can use it, with no text parsing.
        if event.start is None:
            print(f"No time yet. Ask {' and '.join(event.people) or 'the sender'}.")
        else:
            # The model marks the time as UTC, but it means local time, so drop that.
            hours = (event.start.replace(tzinfo=None) - datetime.now()).total_seconds() / 3600
            print(f"Starts in {hours:.0f} hours, on a {event.start:%A}.")


if __name__ == "__main__":
    main()
