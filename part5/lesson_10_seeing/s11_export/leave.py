"""StayDesk answers once, and then the program ends.

python leave.py simple killed      python leave.py batch polite
"""

import asyncio
import os
import signal
import sys
import time

from desk import ask, model
from door import PORT
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http import (
    trace_exporter as otlp,
)
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    SimpleSpanProcessor,
)

KINDS = {
    "simple": SimpleSpanProcessor,  # each span at once
    "batch": BatchSpanProcessor,  # in packs, every 5 seconds
}

if __name__ == "__main__":
    kind, end = sys.argv[1:3]
    model.speed = 20
    address = f"http://127.0.0.1:{PORT}/v1/traces"
    provider = TracerProvider()
    asyncio.run(ask("warm up"))
    provider.add_span_processor(
        KINDS[kind](otlp.OTLPSpanExporter(address))
    )
    trace.set_tracer_provider(provider)
    begin = time.perf_counter()
    asyncio.run(ask("What does a garden-double cost?"))
    print(f"{time.perf_counter() - begin:.2f}", flush=True)
    if end == "killed":
        os.kill(os.getpid(), signal.SIGKILL)
    provider.shutdown()  # polite: send the rest first
