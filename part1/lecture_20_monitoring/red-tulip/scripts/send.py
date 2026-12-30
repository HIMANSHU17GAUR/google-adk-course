"""One question, and the trace goes to the address in OTEL_EXPORTER_OTLP_ENDPOINT."""

import asyncio
import sys

from google.adk.telemetry.setup import maybe_set_otel_providers
from opentelemetry import trace

from scripts.ask import ask

maybe_set_otel_providers()  # reads the address, that's all
print(asyncio.run(ask(sys.argv[1])))
trace.get_tracer_provider().force_flush()  # send the last ones before we go
