"""StayDesk answers one question, and sends its evidence away.

The address comes from outside: OTEL_EXPORTER_OTLP_ENDPOINT.
"""

import asyncio

from desk import ask, model
from google.adk.telemetry.setup import maybe_set_otel_providers
from opentelemetry import _logs, metrics, trace

maybe_set_otel_providers()  # once, when the program starts
model.speed = 20
asyncio.run(ask("Asha asks: is a garden-double free?"))
for provider in (
    trace.get_tracer_provider(),
    metrics.get_meter_provider(),
    _logs.get_logger_provider(),
):
    if hasattr(provider, "force_flush"):
        provider.force_flush()  # do not wait, send it now
