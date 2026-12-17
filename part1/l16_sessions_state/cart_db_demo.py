"""Keep a cart in a SQLite file, so it survives a restart.

Run twice:
  python cart_db_demo.py "Add 2 mangoes"
  python cart_db_demo.py "What is in my cart?"
"""
import asyncio
import sys

from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types

from shopping_cart.agent import root_agent

DB_URL = "sqlite+aiosqlite:///carts.db"
APP, USER, SID = "fruit_shop", "asha", "cart-1"


async def main(text: str):
    sessions = DatabaseSessionService(db_url=DB_URL)
    runner = Runner(agent=root_agent, app_name=APP,
                    session_service=sessions)
    s = await sessions.get_session(
        app_name=APP, user_id=USER, session_id=SID)
    if s is None:
        s = await sessions.create_session(
            app_name=APP, user_id=USER, session_id=SID)
        print("New session created")
    else:
        print(f"Saved session found: {len(s.events)} events")

    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    async for e in runner.run_async(
            user_id=USER, session_id=SID, new_message=msg):
        if e.is_final_response() and e.content:
            print("Agent:", e.content.parts[0].text.strip())

    s = await sessions.get_session(
        app_name=APP, user_id=USER, session_id=SID)
    print("State now:", s.state)


asyncio.run(main(" ".join(sys.argv[1:]) or "Hi"))
