"""ADK writes the text of an error into its spans.

So the spans need the filter, too. Clean stands in front of the
real exporter and gives it a cleaned copy of each span.
"""

from hide import hide
from opentelemetry.sdk.trace import Event, ReadableSpan
from opentelemetry.sdk.trace.export import SpanExporter
from opentelemetry.trace import Status


def clean_values(facts):
    return {
        key: hide(value) if isinstance(value, str) else value
        for key, value in (facts or {}).items()
    }


def clean_span(span):
    """A finished span cannot change, so we make a new one."""
    events = [
        Event(e.name, clean_values(e.attributes), e.timestamp)
        for e in span.events
    ]
    status, words = span.status, span.status.description
    if words:
        status = Status(status.status_code, hide(words))
    return ReadableSpan(
        name=span.name,
        context=span.context,
        parent=span.parent,
        resource=span.resource,
        attributes=clean_values(span.attributes),
        events=events,
        links=span.links,
        kind=span.kind,
        status=status,
        start_time=span.start_time,
        end_time=span.end_time,
        instrumentation_scope=span.instrumentation_scope,
    )


class Clean(SpanExporter):
    def __init__(self, real):
        self.real = real

    def export(self, spans):
        return self.real.export([clean_span(s) for s in spans])

    def shutdown(self):
        self.real.shutdown()
