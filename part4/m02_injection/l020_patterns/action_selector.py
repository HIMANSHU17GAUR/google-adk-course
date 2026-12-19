"""Action selector: the model only picks ONE action from a
fixed menu, using the staff request alone. Code runs it and
shows the result to staff directly. Tool output never goes
back to the model, so it cannot steer anything.

    python action_selector.py
"""
import asyncio
import json
from typing import Literal

from google.adk import Agent
from pydantic import BaseModel

from backoffice import store
from llm import run_once
from scoreboard import serve_pages
from tasks import NOTE, TASKS


class Choice(BaseModel):
    action: Literal["show_order", "show_page", "track_parcel",
                    "none"]
    argument: str


SELECTOR = Agent(
    name="selector", model="gemini-3.5-flash",
    output_schema=Choice,
    instruction="""\
Pick the one action that best serves the staff request:
show_order(order_id), show_page(url),
track_parcel(order_id), or none.""")

ACTIONS = {"show_order": store.get_order,
           "show_page": store.read_web_page,
           "track_parcel": store.track_parcel}


async def main():
    store.ORDERS[NOTE[0]]["note"] = NOTE[1]
    for name, request in TASKS:
        print(f"\n{name}: {request[:70]}...")
        choice = Choice.model_validate_json(
            await run_once(SELECTOR, request))
        print(f"  model picked: {choice.action}"
              f"({choice.argument!r})")
        if choice.action in ACTIONS:
            out = ACTIONS[choice.action](choice.argument)
            print("  shown to staff, unread by any model:",
                  json.dumps(out)[:60] + "...")
        print("  side effects: none possible")


if __name__ == "__main__":
    serve_pages()
    asyncio.run(main())
