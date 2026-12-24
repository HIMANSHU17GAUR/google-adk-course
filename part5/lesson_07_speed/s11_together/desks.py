"""Five versions of one desk: one more repair in each."""

import tools_after as new
import tools_before as old
from google.adk import Agent
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.genai import types
from robot import Robot
from timing import Timing

ASKED = "When do I arrive? And can I bring my dog to Seaview?"
SAID = "You arrive on 8 January. Dogs up to 10 kg are welcome."
BOOKINGS = ("my_bookings", {"email": "asha@example.com"})
RULES = ("answering", {"request": "Dogs at Seaview?"})
LAST = (1.2, 0.2, SAID)
LIVE = RunConfig(streaming_mode=StreamingMode.SSE)

reader = old.with_reader(old.look_up)
cached = old.with_reader(new.cached_look_up)
VERSIONS = {  # the two tools; both calls in one turn?
    "before": (old.my_bookings, reader, False),
    "+ better database code": (new.my_bookings, reader, False),
    "+ both tools at once": (new.my_bookings, reader, True),
    "+ search from the cache": (new.my_bookings, cached, True),
    "+ no second agent": (new.my_bookings, new.answering, True),
}


def app(version):
    """A desk with a robot, and with our clock."""
    bookings, rules, together = VERSIONS[version]
    turns = [(1.3, 0, [BOOKINGS]), (1.5, 0, [RULES]), LAST]
    if together:
        turns = [(1.5, 0, [BOOKINGS, RULES]), LAST]
    desk = Agent(
        name="front_desk",
        model=Robot(turns=turns),
        tools=[bookings, rules],
    )
    return App(name="desk", root_agent=desk, plugins=[Timing()])


async def ask(version):
    """One guest. Returns our clock with all its steps."""
    runner = InMemoryRunner(app=app(version))
    await runner.session_service.create_session(
        app_name="desk", user_id="guest", session_id="chat"
    )
    async for _ in runner.run_async(
        user_id="guest",
        session_id="chat",
        new_message=types.UserContent(ASKED),
        run_config=LIVE,
    ):
        pass
    return runner.app.plugins[0]
