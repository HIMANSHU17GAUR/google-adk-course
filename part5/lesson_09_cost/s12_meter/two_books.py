"""A helper agent: what does the saved chat know about it?

python two_books.py
"""

import asyncio

from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from helper import two_agents
from meter import Meter

SUM = "SELECT count(*), sum(input + thinking + answer) FROM usage"


async def main():
    meter = Meter()
    app = App(
        name="staydesk", root_agent=two_agents(), plugins=[meter]
    )
    runner = InMemoryRunner(app=app)
    await runner.run_debug("Is my dog ok?", session_id="c", quiet=True)
    chat = await runner.session_service.get_session(
        app_name="staydesk", user_id="debug_user_id", session_id="c"
    )
    saved = [e.usage_metadata for e in chat.events]
    saved = [u.total_token_count for u in saved if u]
    calls, tokens = meter.db.execute(SUM).fetchone()
    print("Stand-in model: a front desk and a helper agent")
    print(f"our table        {calls} calls {tokens:>6,} tokens")
    print(f"the saved chat   {len(saved)} calls {sum(saved):>6,} tokens")
    return calls, len(saved)


if __name__ == "__main__":
    asyncio.run(main())
