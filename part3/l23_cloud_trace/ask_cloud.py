"""Three customers ask; traces go to Google Cloud.

The same setup as `adk web --otel_to_cloud`, for a script.
Our JSON logs go to logs/support.jsonl, in Cloud format.
    python ask_cloud.py
"""
import asyncio
import os

import google.auth
from google.adk.runners import InMemoryRunner
from google.adk.telemetry import google_cloud, setup
from google.genai import types
from opentelemetry import trace

from support.agent import app

QUESTIONS = [
    "Where is my TV? Order A-2002.",
    "My kettle from order A-1001 arrived broken. Refund it.",
    "What is the status of order Z-9999?",
]


def send_telemetry_to_google_cloud():
    credentials, project = google.auth.default()
    project = os.environ.get("GOOGLE_CLOUD_PROJECT", project)
    exporters = google_cloud.get_gcp_exporters(
        enable_cloud_tracing=True,
        google_auth=(credentials, project))
    setup.maybe_set_otel_providers(
        [exporters],
        otel_resource=google_cloud.get_gcp_resource(project))


async def main():
    runner = InMemoryRunner(app=app)
    for question in QUESTIONS:
        session = await runner.session_service.create_session(
            app_name=app.name, user_id="customer")
        message = types.Content(
            role="user", parts=[types.Part(text=question)])
        async for event in runner.run_async(
                user_id="customer", session_id=session.id,
                new_message=message):
            if event.is_final_response() and event.content:
                answer = event.content.parts[0].text.strip()
                print(f"Q: {question}\nA: {answer}")


send_telemetry_to_google_cloud()
asyncio.run(main())
trace.get_tracer_provider().shutdown()   # send the last spans
