"""A tool fails. Is the guest's address in the spans?"""

import asyncio
import logging

import desk
from clean_spans import Clean
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    in_memory_span_exporter,
)

MAIL = "asha@example.com"
Memory = in_memory_span_exporter.InMemorySpanExporter
boxes = {"normal": Memory(), "cleaned": Memory()}


def check_rooms(room_type: str, arrive: str, leave: str):
    """Free rooms and the price for a stay."""
    raise ValueError(f"no booking for {MAIL}")


def fail_once():
    """Both boxes get the spans of the same answer."""
    provider = TracerProvider()
    for out in (boxes["normal"], Clean(boxes["cleaned"])):
        provider.add_span_processor(SimpleSpanProcessor(out))
    trace.set_tracer_provider(provider)
    desk.model.speed = 20
    desk.front_desk.tools = [check_rooms]
    try:
        asyncio.run(desk.ask("A room, please"))
    except ValueError:
        pass  # this is what we want to see


def times(name):
    spans = boxes[name].get_finished_spans()
    text = " ".join(span.to_json() for span in spans)
    return len(spans), text.count(MAIL)


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    fail_once()
    print(
        "stand-in model; a tool fails with an address in its text"
    )
    for name in boxes:
        spans, found = times(name)
        print(f"{name:<9}{spans} spans, the address: {found} x")
