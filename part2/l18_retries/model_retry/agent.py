"""Retries for the model call itself (429, 5xx)."""
from google.adk import Agent
from google.adk.models import Gemini
from google.genai import types

root_agent = Agent(
    name="model_retry",
    model=Gemini(
        model="gemini-3.5-flash",
        retry_options=types.HttpRetryOptions(
            attempts=4,            # total tries
            initial_delay=1.0,     # seconds
            max_delay=20.0,
            exp_base=2.0,
            http_status_codes=[429, 500, 502, 503, 504],
        ),
    ),
    instruction="Answer in one short sentence.",
)
