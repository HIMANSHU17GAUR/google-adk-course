"""How does ADK know which model class it needs? It reads the name."""

from google.adk.models import LLMRegistry

NAMES = [
    "gemini-3.8-flash",
    "gemini-4-neon",
    "gemma-4-26b-a4b-it",
    "claude-sonnet-5-6",
    "vertex_ai/openai/gpt-oss-120b-maas",
    "ollama_chat/gemma4:e2b",
    "openai/gpt-oss-120b",
    "projects/my-adk-project/locations/us-central1/endpoints/123",
    "apigee/gemini-3.8-flash",
    "chocolate-9",
]
for name in NAMES:
    try:
        print(f"{name:60} -> {LLMRegistry.resolve(name).__name__}")
    except ValueError as error:
        print(f"{name:60} -> {str(error).splitlines()[0]}")
