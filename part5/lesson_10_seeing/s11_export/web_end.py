"""The web server is told to stop. Does the last pack leave?

Cloud Run sends the same signal, and waits ten seconds. But that
does not help, if nobody sends the pack. (No key, no network.)
"""

import contextlib
import os
import signal
import subprocess
import sys
import time

import httpx
import uvicorn
from desk import ask, model
from door import PORT, close, open_door, parts
from fastapi import FastAPI
from google.adk.telemetry.setup import maybe_set_otel_providers
from opentelemetry import trace

HERE = f"http://127.0.0.1:{PORT + 1}"
DOOR = f"http://127.0.0.1:{PORT}/v1/traces"


@contextlib.asynccontextmanager
async def life(app):
    """After the word yield, the server is about to end."""
    yield
    if "shutdown" in sys.argv:
        trace.get_tracer_provider().shutdown()  # send the rest


app = FastAPI(lifespan=life, telemetry={"operation_spans": False})


@app.get("/health")
def health():
    return {"alive": True}


@app.post("/ask")
async def answer():
    return await ask("What does a garden-double cost?")


def try_one(end):
    """One answer, then the signal. How many spans arrive?"""
    door = open_door()
    address = {"OTEL_EXPORTER_OTLP_TRACES_ENDPOINT": DOOR}
    server = subprocess.Popen(
        [sys.executable, "web_end.py", "serve", end],
        env={**os.environ, **address},
    )
    for _ in range(150):
        with contextlib.suppress(httpx.ConnectError):
            httpx.get(f"{HERE}/health")
            break
        time.sleep(0.2)
    httpx.post(f"{HERE}/ask", timeout=30)
    server.send_signal(signal.SIGTERM)  # the same as Cloud Run
    server.wait()
    names = [s.name for p, t in close(door) for s in parts(p, t)]
    return sum(name != "GET /health" for name in names)


if __name__ == "__main__":
    if "serve" in sys.argv:
        model.speed = 20
        maybe_set_otel_providers()
        uvicorn.run(app, port=PORT + 1, log_level="warning")
    else:
        print("stand-in model; a web server, one answer, 7 spans")
        print(f"{'when the server ends':<24}arrived")
        for end in ("nothing", "shutdown"):
            print(f"{end:<24}{try_one(end)} of 7")
