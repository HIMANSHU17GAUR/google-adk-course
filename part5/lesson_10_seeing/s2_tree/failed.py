"""Four tools that fail. Who notices it: the trace, the plugin?

The trace is made by ADK. The plugin is ADK's LoggingPlugin; the
BigQuery plugin uses the same function to decide.
"""

import asyncio
import contextlib
import io
import logging

import desk
from google.adk.plugins import LoggingPlugin
from tree import kept

desk.model.speed = 20
logging.disable(logging.CRITICAL)  # no long error texts here


def raises():
    raise TimeoutError("the database does not answer")


ENDS = {
    'raise TimeoutError("...")': raises,
    'return {"error": "no room"}': lambda: {"error": "no room"},
    'return {"booked": False}': lambda: {"booked": False},
    'return {"isError": True}': lambda: {"isError": True},
}


def try_one(end):
    """Runs one answer whose tool ends like this."""

    def check_rooms(room_type: str, arrive: str, leave: str):
        """Free rooms and the price for a stay."""
        return end()

    desk.front_desk.tools = [check_rooms]
    kept.clear()
    paper = io.StringIO()
    with contextlib.redirect_stdout(paper):
        with contextlib.suppress(TimeoutError):
            asyncio.run(desk.ask("A room?", LoggingPlugin()))
    tool = next(
        span
        for span in kept.get_finished_spans()
        if span.name.startswith("execute_tool")
    )
    kind = tool.attributes.get("error.type", "looks fine")
    noticed = "TOOL ERROR" in paper.getvalue()
    return kind, "error" if noticed else "looks fine"


if __name__ == "__main__":
    print("stand-in model; a tool that fails, in four ways")
    print(
        f"{'how the tool ends':<30}{'the trace':<16}LoggingPlugin"
    )
    for text, end in ENDS.items():
        trace_says, plugin_says = try_one(end)
        print(f"{text:<30}{trace_says:<16}{plugin_says}")
