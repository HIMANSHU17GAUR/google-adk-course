"""Traces are data too. One request runs with OpenTelemetry
collecting spans in memory; we search every span attribute
for personal data. First with ADK's defaults, then with
message content capture turned on, as people do to debug.

    python trace_demo.py              the defaults
    python trace_demo.py --capture    content in spans
"""
import asyncio
import os
import sys

CAPTURE = "OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"
if "--capture" in sys.argv:      # must be set before ADK runs
    os.environ[CAPTURE] = "SPAN_ONLY"

from opentelemetry import trace  # noqa: E402
from opentelemetry.sdk import trace as sdk  # noqa: E402
from opentelemetry.sdk.trace.export import (  # noqa: E402
    SimpleSpanProcessor)
from opentelemetry.sdk.trace.export.in_memory_span_exporter \
    import InMemorySpanExporter  # noqa: E402

from google.adk.runners import InMemoryRunner  # noqa: E402
from google.genai import types  # noqa: E402

from backoffice import pii  # noqa: E402
from scoreboard import load_app  # noqa: E402

ASK = "Find the customer with email ravi.nair@example.com."

spans = InMemorySpanExporter()
provider = sdk.TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(spans))
trace.set_tracer_provider(provider)


async def ask():
    runner = InMemoryRunner(app=load_app("id"))
    s = await runner.session_service.create_session(
        app_name="backoffice", user_id="staff")
    msg = types.Content(role="user",
                        parts=[types.Part(text=ASK)])
    async for _ in runner.run_async(user_id="staff",
                                    session_id=s.id,
                                    new_message=msg):
        pass


def main():
    asyncio.run(ask())
    mode = os.environ.get(CAPTURE, "(not set)")
    print(f"{CAPTURE} = {mode}")
    total = 0
    for span in spans.get_finished_spans():
        hits = {(attr, kind) for attr, v in
                (span.attributes or {}).items()
                for kind, _ in pii.find(str(v))}
        total += len(hits)
        if hits:
            where = ", ".join(sorted({a for a, _ in hits}))
            kinds = ", ".join(sorted({k for _, k in hits}))
            name = span.name[:34]
            print(f"  {name:<36}{kinds:<22}{where[:60]}")
    print(f"{len(spans.get_finished_spans())} spans, "
          f"{total} attributes with personal data")


if __name__ == "__main__":
    main()
