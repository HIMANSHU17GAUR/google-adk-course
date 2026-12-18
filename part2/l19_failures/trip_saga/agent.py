"""Book a trip. If a later step fails, undo earlier ones."""
from google.adk import Context, Event, Workflow
from google.adk.workflow import RetryConfig, node

FULL = {"main": {"Goa", "Leh"}, "backup": {"Leh"}}


class HotelFull(Exception):
    """No rooms left."""


@node
async def book_flight(node_input: str):
    ref = "FL-" + node_input[:3].upper()
    return {"city": node_input, "ref": ref}


@node(retry_config=RetryConfig(
    max_attempts=2, initial_delay=0.2, jitter=0.0,
    exceptions=[HotelFull]))
async def book_hotel(node_input: dict):
    city, kind = node_input["city"], node_input["kind"]
    if city in FULL[kind]:
        raise HotelFull(f"{kind} hotel full")
    return f"{kind} hotel in {city}"


@node
async def cancel_flight(node_input: dict):
    return f"cancelled {node_input['ref']}"   # the undo step


@node(rerun_on_resume=True)
async def plan_trip(ctx: Context, node_input: str):
    city = node_input.strip().title()
    flight = await ctx.run_node(book_flight, city)
    for kind in ("main", "backup"):           # plan B
        try:
            hotel = await ctx.run_node(
                book_hotel, {"city": city, "kind": kind})
        except Exception:          # never BaseException!
            yield Event(message=f"The {kind} hotel failed.")
            continue
        yield Event(message=f"Booked {flight['ref']} "
                            f"and the {hotel}.")
        return
    undo = await ctx.run_node(cancel_flight, flight)
    yield Event(message=f"No hotel in {city}: {undo}. "
                        "Nothing was charged.")


root_agent = Workflow(
    name="trip_saga",
    edges=[("START", plan_trip)],
)
