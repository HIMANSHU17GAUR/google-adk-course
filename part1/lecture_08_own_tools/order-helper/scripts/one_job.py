"""One tool for everything, or four small tools?"""

import asyncio

from google.adk.agents import Agent

from scripts.helper import ask

log = []


def manage_order(mode: str, order_id: str, value: str = "", value2: str = "", flag: bool = False) -> dict:
    """Manages an order. mode is status, return, address or cancel. value depends on the mode."""
    log.append((mode, order_id, value, value2, flag))
    return {"done": True}


def get_status(order_id: str) -> dict:
    """Shows the status of an order."""
    log.append(("get_status", order_id))
    return {"status": "packed"}

def start_return(order_id: str, reason: str) -> dict:
    """Starts a return. The reason is one short sentence of the customer."""
    log.append(("start_return", order_id, reason))
    return {"done": True}

def change_address(order_id: str, street: str, city: str) -> dict:
    """Changes the delivery address of an order."""
    log.append(("change_address", order_id, street, city))
    return {"done": True}

def cancel_order(order_id: str) -> dict:
    """Cancels an order for ever. Only if the customer has clearly asked for it."""
    log.append(("cancel_order", order_id))
    return {"done": True}


TICKETS = ["Send A-1044 to 7 Hill Street in Pune, please.",
           "The boots from A-1044 are too small, they have to go back.",
           "I do not need A-1044 any more. Is it still in your house?"]


async def main():
    for name, tools in (("ONE BIG TOOL", [manage_order]),
                        ("FOUR SMALL TOOLS", [get_status, start_return, change_address, cancel_order])):
        print(name)
        agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=tools,
                      instruction="You help customers of a shop. Max 20 words.")
        for ticket in TICKETS:
            log.clear()
            await ask(agent, ticket)
            print("  ", ticket)
            for line in log:
                print("      ", line)


asyncio.run(main())
