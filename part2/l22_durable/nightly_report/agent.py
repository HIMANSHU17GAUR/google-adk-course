"""A three-step job that can survive a crash."""
import asyncio
import os
from pathlib import Path

from google.adk import Event, Workflow
from google.adk.apps import App, ResumabilityConfig

LOG = Path(__file__).parent.parent / "steps.log"


def note(step: str):           # proof of what really ran
    with LOG.open("a") as f:
        f.write(step + "\n")


async def fetch_sales(node_input: str):
    note("fetch_sales ran")
    await asyncio.sleep(1)           # imagine 10 slow minutes
    return {"orders": 1240, "revenue": 865000}


async def build_report(node_input: dict):
    note("build_report ran")
    if os.environ.get("CRASH") == "1":
        os._exit(1)                  # simulate a power cut
    return (f"Orders {node_input['orders']}, "
            f"revenue Rs {node_input['revenue']}")


async def publish(node_input: str):
    note("publish ran")
    return Event(message=f"Published: {node_input}")


root_agent = Workflow(
    name="nightly_report",
    edges=[("START", fetch_sales, build_report, publish)],
)

app = App(
    name="nightly_report",
    root_agent=root_agent,
    resumability_config=ResumabilityConfig(is_resumable=True),
)
