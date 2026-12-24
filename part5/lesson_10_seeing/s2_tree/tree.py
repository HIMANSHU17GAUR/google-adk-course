"""One answer as a tree: who worked when, and for how long?

python tree.py price        python tree.py dog
"""

import asyncio
import sys

from desk import ask
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    in_memory_span_exporter,
)

QUESTIONS = {
    "price": "What does a garden-double cost, 8 to 10 January?",
    "dog": "Can I bring my dog to Seaview?",
}
WAITS = {  # the search (0.4) and the reader (4.5) are a guess
    "price": "with the waits of a real run",
    "dog": "waits of a real run; 0.4 and 4.5 are a guess",
}
WIDE = 30  # letters for the longest bar
kept = (
    in_memory_span_exporter.InMemorySpanExporter()
)  # a list in memory, for the lab
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(kept))
trace.set_tracer_provider(provider)


def seconds(span, zero):
    """Start and end, counted from the start of the answer."""
    return (span.start_time - zero) / 1e9, (
        span.end_time - zero
    ) / 1e9


def rows(spans, parent=None, depth=0):
    """Each span, and right under it the spans that it started."""
    for span in sorted(spans, key=lambda s: s.start_time):
        if (span.parent and span.parent.span_id) == parent:
            yield depth, span
            yield from rows(
                spans, span.context.span_id, depth + 1
            )


def show(spans):
    lines = list(rows(spans))
    zero = lines[0][1].start_time
    _, whole = seconds(lines[0][1], zero)
    print(f"{'':<37}{'from':>6}{'took':>6}")
    for depth, span in lines:
        start, end = seconds(span, zero)
        first = round(start / whole * WIDE)
        bar = "#" * max(1, round((end - start) / whole * WIDE))
        name = "  " * depth + span.name
        print(
            f"{name:<37}{start:6.2f}{end - start:6.2f}"
            f"  {' ' * first}{bar}"
        )


if __name__ == "__main__":
    asyncio.run(ask("warm up"))
    kept.clear()
    question = QUESTIONS[sys.argv[1]]
    print("stand-in model,", WAITS[sys.argv[1]])
    print("guest:   ", question)
    print("staydesk:", asyncio.run(ask(question)))
    show(kept.get_finished_spans())
