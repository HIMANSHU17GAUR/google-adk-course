"""Our own steps in the trace: python -m scripts.own_span"""

import sys
import time

from opentelemetry import trace

import shop.tools as shop

tracer = trace.get_tracer("red-tulip")


def free_times(day: str) -> dict:
    """Asks the delivery partner which times are still free on this day."""
    with tracer.start_as_current_span("log in at the partner"):
        time.sleep(0.2)
    with tracer.start_as_current_span("ask the partner") as span:
        span.set_attribute("shop.day", day)
        time.sleep(1.5)
    with tracer.start_as_current_span("sort the times"):
        return {"day": day, "free": ["9 to 11", "14 to 16", "18 to 20"]}


shop.free_times = free_times
sys.argv = ["trace", "Which delivery times are free on Friday?"]
import scripts.trace  # noqa: E402, F401  asks the question, and draws the picture
