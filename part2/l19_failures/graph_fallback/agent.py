"""In a graph: catch one known error, route to plan B."""
from google.adk import Event, Workflow


class RateApiDown(Exception):
    """The live exchange-rate service is down."""


def live_rate(node_input: str):
    try:
        raise RateApiDown("timeout")   # simulate an outage
    except RateApiDown:            # one known error only
        return Event(output=node_input, route="fallback")


def cached_rate(node_input: str):
    return Event(message="Using yesterday's rate: 1 USD = "
                         "Rs 88.2 (marked as not live).")


def fresh_rate(node_input: str):
    return Event(message="Live rate: 1 USD = Rs 88.4")


root_agent = Workflow(
    name="graph_fallback",
    edges=[("START", live_rate),
           (live_rate, {"fallback": cached_rate,
                        "live": fresh_rate})],
)
