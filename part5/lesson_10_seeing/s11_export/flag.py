"""The last number in the header: 01 = record it, 00 = do not.

python flag.py
OTEL_TRACES_SAMPLER=always_on python flag.py
"""

from desk import ask, model
from fastapi import FastAPI
from fastapi.testclient import TestClient
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    in_memory_span_exporter,
)

kept = in_memory_span_exporter.InMemorySpanExporter()
provider = TracerProvider()  # it reads OTEL_TRACES_SAMPLER
provider.add_span_processor(SimpleSpanProcessor(kept))
trace.set_tracer_provider(provider)
model.speed = 20
app = FastAPI(telemetry={"operation_spans": False})
TRACE = "4bf92f3577b34da6a3ce929d0e0e4736"
PARENT = f"00-{TRACE}-00f067aa0ba902b7"
HEADERS = {
    "no header": {},
    "ends with 01": {"traceparent": f"{PARENT}-01"},
    "ends with 00": {"traceparent": f"{PARENT}-00"},
}


@app.post("/ask")
async def answer():
    """Tells us the trace id that a log line would get here."""
    await ask("What does a garden-double cost?")
    now = trace.get_current_span().get_span_context()
    return f"{now.trace_id:032x}"


if __name__ == "__main__":
    print("stand-in model; one request for each header")
    print(f"{'traceparent':<16}{'spans':<7}trace id for the logs")
    web = TestClient(app)
    for name, headers in HEADERS.items():
        kept.clear()
        number = web.post("/ask", headers=headers).json()
        same = "the same" if number == TRACE else "a new one"
        count = len(kept.get_finished_spans())
        print(f"{name:<16}{count:<7}{same}")
