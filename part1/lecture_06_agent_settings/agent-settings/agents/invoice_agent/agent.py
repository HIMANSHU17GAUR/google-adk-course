"""Reads one invoice, and returns a clean form."""

from pathlib import Path

from google.adk.agents import Agent
from google.genai import types

from .schema import Invoice

root_agent = Agent(
    name="invoice_agent",
    model="gemini-3.8-flash",
    description="Reads an invoice, and returns its data as a form.",
    instruction=Path(__file__).with_name("instruction.md").read_text(),
    output_schema=Invoice,
    output_key="invoice",
    include_contents="none",
    generate_content_config=types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(thinking_level="LOW"),
        max_output_tokens=4000,
    ),
)
