"""Where does the time go? One question as a picture: python -m scripts.trace "..." """

import asyncio
import sys

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from scripts.ask import ask

box = InMemorySpanExporter()
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(box))
trace.set_tracer_provider(provider)

print(asyncio.run(ask(sys.argv[1])), "\n")
spans = sorted(box.get_finished_spans(), key=lambda s: s.start_time)
begin, end = spans[0].start_time, max(s.end_time for s in spans)
parents = {s.context.span_id: s.parent.span_id if s.parent else None for s in spans}


def depth(span_id) -> int:
    return 0 if parents.get(span_id) is None else 1 + depth(parents[span_id])


for s in spans:
    left = int((s.start_time - begin) / (end - begin) * 40)
    width = max(1, round((s.end_time - s.start_time) / (end - begin) * 40))
    name = "  " * depth(s.context.span_id) + s.name
    tokens = s.attributes.get("gen_ai.usage.input_tokens", "")
    print(f"{name:<44}{(s.end_time - s.start_time) / 1e9:>5.1f} s  {' ' * left}{'█' * width:<{41 - left}}{tokens}")
if "-v" in sys.argv:
    for s in spans:
        print("\n" + s.name)
        for key, value in s.attributes.items():
            print("   ", key, "=", str(value)[:90])
