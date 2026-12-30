"""What do our own traces know about the patient? python -m scripts.traces normal | open"""

import asyncio
import os
import sys

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

# Somebody was looking for a mistake, and has switched on the texts.
if "open" in sys.argv:
    os.environ["OTEL_SEMCONV_STABILITY_OPT_IN"] = "gen_ai_latest_experimental"
    os.environ["OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"] = "SPAN_ONLY"

from agents.front_desk.agent import root_agent  # noqa: E402
from scripts.ask import talk  # noqa: E402

book = InMemorySpanExporter()
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(book))
trace.set_tracer_provider(provider)

if __name__ == "__main__":
    asyncio.run(talk(root_agent, "Hello! When is my appointment?"))
    print("\nin the traces:")
    for span in book.get_finished_spans():
        found = [
            f"{key}: ...{str(value)[max(0, str(value).find('knee') - 25) :][:42]}..."
            for key, value in span.attributes.items()
            if "knee" in str(value)
        ]
        print(f"  {span.name:<40}{found[0] if found else 'nothing about the illness'}")
