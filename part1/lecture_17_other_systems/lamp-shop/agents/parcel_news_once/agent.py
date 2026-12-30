"""The same agent, but safer: normal news costs nothing, and nobody gets the same letter twice."""

import json
from pathlib import Path

from google.adk import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools import ToolContext
from google.genai import types

from agents.parcel_news.agent import INSTRUCTION
from agents.parcel_news.letters import find_customer, write_to_customer

DONE = Path("done.txt")
IMPORTANT = ("damaged", "address_missing", "lost")


def only_important(callback_context: CallbackContext) -> types.Content | None:
    """Reads the news before any model. A normal step on the way needs no letter."""
    news = json.loads(callback_context.user_content.parts[0].text)["data"]
    if news["kind"] not in IMPORTANT:
        return types.ModelContent(f"Nothing to do: {news['kind']}")


def write_once(customer: str, text: str, tool_context: ToolContext) -> str:
    """Writes one letter to a customer."""
    news = tool_context.state["trigger_delivery"]              # ADK puts it there: who has sent it, and its number
    key = f"{news['subscription']}/{news['id']}"
    if DONE.exists() and key in DONE.read_text().splitlines():
        return "This letter was already sent. Do nothing."
    answer = write_to_customer(customer, text)
    with DONE.open("a") as file:
        file.write(key + "\n")
    return answer


root_agent = Agent(
    name="parcel_news_once",
    model="gemini-3.5-flash-lite",
    instruction=INSTRUCTION,
    tools=[find_customer, write_once],
    before_agent_callback=only_important,
)
