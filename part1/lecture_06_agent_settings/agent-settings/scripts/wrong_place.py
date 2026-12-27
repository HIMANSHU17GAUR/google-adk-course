"""Settings in the wrong place. ADK tells you where they belong."""

from google.adk.agents import Agent
from google.genai import types

Config = types.GenerateContentConfig
TRIES = {
    "temperature=0.2": lambda: Agent(name="a", temperature=0.2),
    "system_instruction=": lambda: Agent(name="a", system_instruction="Hi"),
    "config(system_instruction)": lambda: Agent(
        name="a", generate_content_config=Config(system_instruction="Hi")
    ),
    "config(response_schema)": lambda: Agent(
        name="a", generate_content_config=Config(response_schema={"type": "OBJECT"})
    ),
    "instructions= (one s too many)": lambda: Agent(name="a", instructions="Hi"),
}
for name, build in TRIES.items():
    try:
        build()
    except ValueError as error:
        text = str(error).split("Value error, ")[-1].split(" [type")[0]
        print(f"{name}\n   -> {' '.join(text.split())[:210]}")
