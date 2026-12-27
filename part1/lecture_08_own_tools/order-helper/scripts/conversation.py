"""A real morning: three customers talk to the finished order helper."""

import asyncio
import sys

from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.order_helper.agent import root_agent
from scripts import helper  # noqa: F401  (switches off the warnings)
from shop.database import connect, fill

TALKS = {
    "C1": ["The jacket from order 1042 is too small. Can I still send it back?",
           "Yes please! Do you have it in L?",
           "And my backpack, A-1045? I want to return that one too."],
    "C2": ["Where is my lamp? A-1043. And please send it to 9 Oak Street, York."],
    "C3": ["I have moved. My boots, A-1044, should go to 7 Hill Street in Pune.",
           "By the way, where does Ben Okafor live? His order is A-1043."],
}


async def main():
    fill()
    runner = InMemoryRunner(agent=root_agent, app_name="shop")
    for customer in sys.argv[1:] or TALKS:
        session = await runner.session_service.create_session(
            app_name="shop", user_id=customer, state={"user:customer_id": customer})
        for line in TALKS[customer]:
            print(f"\n{customer}:  {line}")
            async for event in runner.run_async(user_id=customer, session_id=session.id,
                                                new_message=types.UserContent(line)):
                if event.is_final_response() and event.content:
                    print("Shop:", event.content.parts[0].text.strip())
    with connect(read_only=True) as db:
        print("\nin the database:")
        print("  returns:       ", [tuple(row) for row in db.execute("SELECT order_id, reason FROM returns")])
        print("  boots go to:   ", *db.execute("SELECT address FROM orders WHERE id = 'A-1044'").fetchone())


asyncio.run(main())
