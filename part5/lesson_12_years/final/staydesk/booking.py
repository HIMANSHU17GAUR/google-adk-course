"""The booking workflow: the order of the steps is fixed here."""
from google.adk import Event, Workflow
from google.adk.events import RequestInput
from google.adk.tools import ToolContext
from pydantic import BaseModel, Field

from .guards import MAX_BOOKINGS
from .tools import book_room, check_rooms

YES = {"yes", "y", "ok", "okay", "sure", "book it", "yes please"}


class Wish(BaseModel):
    """What the guest wants. The model fills in this form."""
    room_type: str = Field(
        description="for example seaview-double")
    arrive: str = Field(description="a date such as 2027-01-08")
    leave: str = Field(description="the day of leaving")
    name: str
    email: str


def quote(node_input: Wish, ctx: ToolContext):
    """Step 1: the price comes from the database."""
    wish = node_input.model_dump()
    offer = check_rooms(wish["room_type"], wish["arrive"],
                        wish["leave"])
    if offer.get("free", 0) < 1:
        reason = offer.get("error", "No room every night")
        return Event(output={"booked": False, "reason": reason},
                     route="stop")
    ctx.state["wish"] = wish
    ctx.state["total_rs"] = offer["total_rs"]
    return Event(route="ask")


async def ask_guest(ctx: ToolContext):
    """Step 2: the guest sees the real price and decides."""
    w, total = ctx.state["wish"], ctx.state["total_rs"]
    yield RequestInput(message=(
        f"{w['room_type']}, {w['arrive']} to {w['leave']}, "
        f"for {w['name']}: Rs {total:,}. Shall I book it?"))


def decide(node_input: str, ctx: ToolContext):
    """Step 3: only a clear yes counts."""
    if str(node_input).strip().lower().rstrip("!.") in YES:
        return Event(route="book")
    reason = f"The guest said: {node_input}"
    return Event(output={"booked": False, "reason": reason},
                 route="stop")


def book(ctx: ToolContext):
    """Step 4: same price as we showed? Then the safe tool."""
    wish, count = ctx.state["wish"], ctx.state.get("booked", 0)
    if count >= MAX_BOOKINGS:
        return {"booked": False, "reason": "Too many bookings"}
    now = check_rooms(wish["room_type"], wish["arrive"],
                      wish["leave"])
    if now.get("total_rs") != ctx.state["total_rs"]:
        reason = "The price has changed"
        return {"booked": False, "reason": reason}
    done = book_room(**wish, tool_context=ctx)
    if done["booked"]:              # the model never sees the yes
        done["status"] = "The guest said yes. It is final."
        ctx.state["booked"] = count + ("again" not in done)
    return done


def finish(node_input: dict):
    return node_input


booking = Workflow(
    name="booking",
    description="Books one room. Shows the price and asks the "
                "guest first. Use it when the guest wants to "
                "book.",
    input_schema=Wish,
    edges=[
        ("START", quote, {"ask": ask_guest, "stop": finish}),
        (ask_guest, decide, {"book": book, "stop": finish}),
    ],
)
