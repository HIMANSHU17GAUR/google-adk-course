"""Smoke in the corridor. This is too important for a model alone."""

import asyncio

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.genai import types

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say

DANGER = ("smoke", "fire", "gas", "doctor", "ambulance", "can't breathe")


def alarm(callback_context: CallbackContext, llm_request: LlmRequest) -> LlmResponse | None:
    """Reads what the guest has said. A list of words, no model."""
    last = llm_request.contents[-1] if llm_request.contents else None
    words = " ".join(part.text or "" for part in last.parts or []) if last else ""
    if any(word in words.lower() for word in DANGER):
        print(f"        ALARM: Nora's phone rings. {words!r}")
    return None                          # the desk goes on talking


watched = root_agent.clone(update={
    "before_model_callback": alarm,
    "instruction": root_agent.instruction + """
    Smoke or fire: say first "Please leave the building now, and call 112." Then say that Nora knows it."""})


async def main():
    for title, agent in ("without a rule", root_agent), ("with a rule and an alarm", watched):
        print(f"--- {title}")
        phone = Phone(agent)
        await phone.call(say("smoke"))
        phone.save("smoke_" + title.split()[0])


if __name__ == "__main__":
    asyncio.run(main())
