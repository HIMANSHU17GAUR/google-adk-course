"""Retries with backoff, and a time limit per attempt."""
import asyncio
import re

from google.adk import Context, Event, Workflow
from google.adk.workflow import (
    NodeTimeoutError, RetryConfig, node)


class CourierDown(Exception):
    """The courier API is temporarily unavailable."""


@node(
    retry_config=RetryConfig(
        max_attempts=4,          # 1 try + 3 retries
        initial_delay=0.5,       # then 1.0, then 2.0 seconds
        jitter=0.0,              # fixed waits, for the demo
        exceptions=[CourierDown, NodeTimeoutError],
    ),
    timeout=2.0,                 # seconds per attempt
)
async def track(ctx: Context, node_input: str):
    parcel = node_input.strip().upper()
    if not re.fullmatch(r"PK-\d{4}", parcel):
        raise ValueError(f"Bad id: {parcel}")  # not retried
    yield Event(message=f"Courier API, attempt "
                        f"{ctx.attempt_count}")
    if ctx.attempt_count == 1:
        raise CourierDown("503 Service Unavailable")
    if ctx.attempt_count == 2:
        await asyncio.sleep(10)  # hangs: the timeout stops it
    yield {"parcel": parcel, "status": "out for delivery"}


def report(node_input: dict):
    return Event(message=f"{node_input['parcel']}: "
                         f"{node_input['status']}")


root_agent = Workflow(
    name="tracker",
    edges=[("START", track, report)],
)
