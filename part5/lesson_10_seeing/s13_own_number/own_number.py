"""Three good answers, and one broken tool. What do we count?"""

import asyncio
import logging

import desk
from count_tools import CountTools
from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import InMemoryMetricReader

logging.getLogger("google_adk").setLevel(logging.CRITICAL)
desk.model.speed = 20  # here the times are not important
memory = InMemoryMetricReader()  # keeps the numbers here
metrics.set_meter_provider(MeterProvider([memory]))
SHOW = {
    "gen_ai.execute_tool.duration": "ADK makes it by itself",
    "staydesk.tool.calls": "our plugin",
}
LABELS = {  # the name of the label, and what we print
    "gen_ai.tool.name": "tool",
    "error.type": "error",
    "tool": "tool",
    "hotel": "hotel",
    "outcome": "outcome",
}
ROOM = "What does a garden-double cost?"
DOG = "Can I bring my dog to Seaview?"


def ask(question):
    try:
        asyncio.run(desk.ask(question, CountTools("count")))
    except Exception as problem:
        print("one answer failed:", type(problem).__name__)


def four_answers():
    for question in (ROOM, ROOM, DOG):
        ask(question)
    desk.hotel.execute("DROP TABLE stock")  # now the tool breaks
    ask(ROOM)


def points(name):
    """One point is one number with its own set of labels."""
    data = memory.get_metrics_data().resource_metrics[0]
    return [
        point
        for scope in data.scope_metrics
        for metric in scope.metrics
        if metric.name == name
        for point in metric.data.data_points
    ]


def words(point):
    times = getattr(point, "count", None) or point.value
    labels = point.attributes
    text = "  ".join(
        f"{LABELS[key]}={labels[key]}" for key in LABELS if key in labels
    )
    return f"{times} x  {text}"


if __name__ == "__main__":
    print("stand-in model; four answers")
    four_answers()
    for name, maker in SHOW.items():
        print(f"{name}  ({maker})")
        for point in points(name):
            print("  " + words(point))
