"""Process 1: the page. It gives the trace to the agent."""

import os

import httpx
import seeing
from fastapi import FastAPI
from opentelemetry import propagate, trace
from pydantic import BaseModel

log = seeing.start("page")
tracer = trace.get_tracer("page")
app = FastAPI(telemetry={"operation_spans": False})
agent = httpx.AsyncClient(
    base_url="http://127.0.0.1:55832", timeout=30
)
WITH_HEADER = os.environ.get("HEADER") != "off"


class Said(BaseModel):
    guest: str
    text: str


@app.get("/health")
def health():
    return {"alive": True}


@app.post("/say")
async def say(said: Said):
    with tracer.start_as_current_span("call the agent"):
        headers = {}
        if WITH_HEADER:
            propagate.inject(headers)  # adds: traceparent
        got = await agent.post(
            "/ask", json=said.model_dump(), headers=headers
        )
    log.info("answer sent, status %s", got.status_code)
    number = trace.get_current_span().get_span_context().trace_id
    return {
        "text": got.json()["text"],
        "reference": f"{number:032x}"[:8],  # the guest sees this
        "header": headers.get("traceparent"),
    }
