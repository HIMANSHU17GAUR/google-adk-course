"""Keeps everything that ADK sends out, in lists in memory."""

import asyncio

from desk import ask, model
from opentelemetry import _logs, metrics, trace
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.sdk._logs.export import (
    InMemoryLogRecordExporter,
    SimpleLogRecordProcessor,
)
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import InMemoryMetricReader
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor,
    in_memory_span_exporter,
)

model.speed = 20  # here the times are not important

spans = in_memory_span_exporter.InMemorySpanExporter()
tracing = TracerProvider()
tracing.add_span_processor(SimpleSpanProcessor(spans))
trace.set_tracer_provider(tracing)

logs = InMemoryLogRecordExporter()
logging = LoggerProvider()
logging.add_log_record_processor(SimpleLogRecordProcessor(logs))
_logs.set_logger_provider(logging)

numbers = InMemoryMetricReader()
metrics.set_meter_provider(MeterProvider([numbers]))


def one_answer(question, **more):
    """Asks StayDesk once. Returns the spans and the logs."""
    spans.clear()
    logs.clear()
    asyncio.run(ask(question, **more))
    return spans.get_finished_spans(), [
        log.log_record for log in logs.get_finished_logs()
    ]
