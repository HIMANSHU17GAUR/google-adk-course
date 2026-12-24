"""ADK measures every step, too. Here is its own trace."""

import asyncio

from desk import ASKED, app
from one_answer import ask
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    in_memory_span_exporter,
)

KEPT = in_memory_span_exporter.InMemorySpanExporter()
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(KEPT))
trace.set_tracer_provider(provider)


def show(spans, parent=None, depth=0):
    """Each span, and under it the spans that it started."""
    for span in sorted(spans, key=lambda s: s.start_time):
        above = span.parent and span.parent.span_id
        if above == parent:
            took = (span.end_time - span.start_time) / 1e9
            print(f"{took:6.2f}  {'  ' * depth}{span.name}")
            show(spans, span.context.span_id, depth + 1)


asyncio.run(ask(app(), ASKED))  # warm up, not counted
KEPT.clear()
asyncio.run(ask(app(), ASKED))
print("stand-in model; the trace of ADK 2.17.1, in seconds")
show(KEPT.get_finished_spans())
