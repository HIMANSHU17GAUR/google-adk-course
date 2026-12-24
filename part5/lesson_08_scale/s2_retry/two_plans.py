"""Two retry plans for StayDesk: chat and night."""

from google.adk import Agent
from google.genai import types

CHAT = types.HttpOptions(
    timeout=30_000,  # milliseconds, for each try
    retry_options=types.HttpRetryOptions(attempts=2, jitter=2),
)
NIGHT = types.HttpOptions(
    timeout=30_000,
    retry_options=types.HttpRetryOptions(attempts=5, jitter=8),
)


def desk(plan):
    return Agent(
        name="front_desk",
        model="gemini-3.5-flash",
        generate_content_config=types.GenerateContentConfig(
            http_options=plan
        ),
    )
