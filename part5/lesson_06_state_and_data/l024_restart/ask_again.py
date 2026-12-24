"""Does StayDesk ask for a yes that it already has?

python ask_again.py 10
"""

import asyncio
import os
import re
import sys
import tempfile
from pathlib import Path

os.environ["STAYDESK_DB"] = str(
    Path(tempfile.mkdtemp()) / "staydesk.db"
)

from google.adk.runners import InMemoryRunner
from google.genai import types
from staydesk.agent import root_agent

ASK = "adk_request_input"
WISH = (
    "Please book garden-double from 2027-01-{} to 2027-01-{} "
    "for Asha Rao, asha{}@example.com"
)
AGAIN = re.compile(
    r"(like|want|need) (me )?to (confirm|book|proceed|finali)"
    r"|please confirm|shall i",
    re.I,
)


async def one_guest(n):
    runner = InMemoryRunner(agent=root_agent, app_name="staydesk")
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id="guest"
    )
    day = 6 + n  # another night for each guest
    text = WISH.format(f"{day:02}", f"{day + 1:02}", n)
    part = types.Part(text=text)
    for _ in range(2):  # the wish, and then the yes
        said = ""
        async for event in runner.run_async(
            user_id="guest",
            session_id=chat.id,
            new_message=types.Content(role="user", parts=[part]),
        ):
            for p in (event.content and event.content.parts) or []:
                if p.function_call and p.function_call.name == ASK:
                    part = types.Part(
                        function_response=types.FunctionResponse(
                            id=p.function_call.id,
                            name=ASK,
                            response={"result": "yes"},
                        )
                    )
                if p.text and not p.thought:
                    said += p.text
    return said.strip()


async def main(count):
    asked = numbers = 0
    for n in range(count):
        said = await one_guest(n)
        again = bool(AGAIN.search(said))
        asked += again
        numbers += "SD-" in said
        print("ASKS AGAIN" if again else "fine      ", said)
    print(f"Asked again: {asked} of {count}")
    print(f"Said the booking number: {numbers} of {count}")


asyncio.run(main(int(sys.argv[1])))
