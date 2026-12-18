"""Two customers ask the support app; traces go to OTLP.

    OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 \
    python ask.py
"""
import asyncio

from google.adk.runners import InMemoryRunner
from google.adk.telemetry import setup
from google.genai import types
from opentelemetry import trace

from support.agent import app

QUESTIONS = [
    "Where is my TV? Order A-2002.",
    "My kettle from order A-1001 arrived broken. Refund it.",
]


async def ask(runner, question):
    session = await runner.session_service.create_session(
        app_name=app.name, user_id="customer")
    message = types.Content(role="user",
                            parts=[types.Part(text=question)])
    async for event in runner.run_async(
            user_id="customer", session_id=session.id,
            new_message=message):
        if event.is_final_response() and event.content:
            answer = event.content.parts[0].text.strip()
            print(f"Q: {question}\nA: {answer}\n")


async def main():
    runner = InMemoryRunner(app=app)
    for question in QUESTIONS:
        await ask(runner, question)


setup.maybe_set_otel_providers()    # OTLP, from OTEL_* env
asyncio.run(main())
provider = trace.get_tracer_provider()
if hasattr(provider, "shutdown"):
    provider.shutdown()                # send the last spans
