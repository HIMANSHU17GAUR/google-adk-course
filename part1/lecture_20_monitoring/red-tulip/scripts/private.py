"""Which places know the phone number of the customer? python -m scripts.private"""

import asyncio
import logging
import os
from io import StringIO

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from scripts.ask import ask
from watch.meter import NOTEBOOK

PHONE = "030 555 0199"
box, book = InMemorySpanExporter(), StringIO()
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(box))
trace.set_tracer_provider(provider)
adk = logging.getLogger("google_adk")
adk.addHandler(logging.StreamHandler(book))
adk.propagate = False
adk.setLevel(os.getenv("LEVEL", "INFO"))

asyncio.run(ask(f"Where is my order T-502? My phone number is {PHONE}."))
places = {
    f"logs, level {os.getenv('LEVEL', 'INFO')}": book.getvalue(),
    "our own notebook": NOTEBOOK.read_text(),
    "traces": "".join(str(dict(s.attributes)) for s in box.get_finished_spans()),
}
for place, text in places.items():
    print(f"{place:<20}{'KNOWS THE NUMBER' if PHONE in text else 'fine':<18}{len(text):>7} letters")
