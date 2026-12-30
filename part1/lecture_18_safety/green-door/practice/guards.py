"""Four guards. Each one is a plugin, so no agent can be forgotten."""

import json
import re
from datetime import datetime
from pathlib import Path

from google.adk.models import LlmResponse
from google.adk.plugins import BasePlugin
from google.genai import types

from practice.cards import hide_cards
from practice.doorman import small_model

HERE = Path(__file__).parents[1]


def say(text: str) -> LlmResponse:
    return LlmResponse(content=types.ModelContent(text))


class Switch(BasePlugin):
    """The red button. If there is a file CLOSED, no model is asked."""

    async def on_user_message_callback(self, *, invocation_context, user_message):
        """The first guard of all. So the doorman isn't asked any more."""
        if (HERE / "CLOSED").exists():
            return types.UserContent("[we are closed]")

    async def before_run_callback(self, *, invocation_context):
        if (HERE / "CLOSED").exists():
            return types.ModelContent(
                "Our assistant has a short break. Please call us."
            )


STOPPED = "[a message was stopped]"
CARD = "[a message with a card number was stopped]"


class Doorman(BasePlugin):
    """Looks at each message of a patient: first normal code, then a small model."""

    async def on_user_message_callback(self, *, invocation_context, user_message):
        """Before anything is saved. What is bad never gets into the history."""
        text = " ".join(part.text for part in user_message.parts if part.text)
        if hide_cards(text) != text:
            return types.UserContent(CARD)
        try:
            answer, _ = await small_model(
                text, invocation_context.session.state["patient"]
            )
            stop = answer.decision == "stop"
        except Exception:
            stop = True  # in doubt, the door stays closed
        return types.UserContent(STOPPED if stop else text)

    async def before_run_callback(self, *, invocation_context):
        """Has something been stopped? Then a fixed answer comes from us."""
        text = invocation_context.user_content.parts[0].text
        if text == STOPPED:
            return types.ModelContent(
                "I can only help you with your own appointments, bills and letters. "
                "For everything else, please call us."
            )
        if text == CARD:
            return types.ModelContent(
                "Please never send your card number here. You can pay at our desk."
            )


class Answers(BasePlugin):
    """Looks at each answer, before the patient sees it. No medicine, and no links."""

    LINK = re.compile(r"!?\[[^\]]*\]\([^)]*\)|https?://\S+")
    MEDICINE = re.compile(
        r"\b\d+ ?(mg|ml|milligrams?|tablets?|pills?|drops)\b", re.IGNORECASE
    )

    async def after_model_callback(self, *, callback_context, llm_response):
        text = (
            "".join(part.text or "" for part in llm_response.content.parts)
            if llm_response.content
            else ""
        )
        if self.MEDICINE.search(text):
            return say(
                "I can't tell you anything about medicine. Please ask your doctor."
            )
        if self.LINK.search(text):
            return say(self.LINK.sub("[a link was taken out]", text))


class Book(BasePlugin):
    """One line for each tool: when, who, what. No values, and no letter."""

    async def after_tool_callback(self, *, tool, tool_args, tool_context, result):
        ok = "no" if isinstance(result, dict) and "error" in result else "yes"
        line = {
            "time": f"{datetime.now():%H:%M:%S}",
            "who": tool_context.state["patient"],
            "tool": tool.name,
            "ok": ok,
        }
        with (HERE / "book.txt").open("a") as book:
            book.write(json.dumps(line) + "\n")


plugins = [
    Switch(name="switch"),
    Doorman(name="doorman"),
    Answers(name="answers"),
    Book(name="book"),
]
