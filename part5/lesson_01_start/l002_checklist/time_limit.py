from google.adk.agents import Agent
from google.genai import types

wait = types.HttpOptions(timeout=30_000)   # milliseconds

agent = Agent(
    name="staydesk",
    model="gemini-3.5-flash",
    generate_content_config=types.GenerateContentConfig(
        http_options=wait),
)
