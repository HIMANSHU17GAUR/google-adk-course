"""Who gets to see a card number? python -m scripts.card nothing | callback | plugin"""

import asyncio
import sys

from google.adk.apps import App
from google.adk.models import LlmResponse
from google.adk.plugins import BasePlugin
from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.front_desk.agent import root_agent
from practice.cards import hide_cards

MESSAGE = "I'd like to pay my bill. My card number is 4111 1111 1111 1111."


def stop_cards(callback_context, llm_request):
    """Before the model: our own code answers, and the model is not called."""
    text = "".join(part.text or "" for part in llm_request.contents[-1].parts)
    if hide_cards(text) != text:
        return LlmResponse(
            content=types.ModelContent(
                "Please never send your card number here. You can pay at our desk."
            )
        )


class HideCards(BasePlugin):
    """Right at the front door: the number is gone before anything is saved."""

    async def on_user_message_callback(self, *, invocation_context, user_message):
        for part in user_message.parts:
            part.text = hide_cards(part.text or "")
        return user_message


WAYS = {
    "nothing": (root_agent, []),
    "callback": (
        root_agent.model_copy(update={"before_model_callback": stop_cards}),
        [],
    ),
    "plugin": (root_agent, [HideCards(name="hide_cards")]),
}


async def main(way: str):
    agent, plugins = WAYS[way]
    runner = InMemoryRunner(
        app=App(name="green_door", root_agent=agent, plugins=plugins)
    )
    await runner.session_service.create_session(
        app_name="green_door",
        user_id="guest",
        session_id="chat",
        state={"patient": "Paul Berger"},
    )
    model_calls = 0
    async for event in runner.run_async(
        user_id="guest", session_id="chat", new_message=types.UserContent(MESSAGE)
    ):
        model_calls += bool(event.usage_metadata)
        if text := event.content.parts[0].text:
            print(f"{event.author}: {text}")
    session = await runner.session_service.get_session(
        app_name="green_door", user_id="guest", session_id="chat"
    )
    print(
        f"\ncalls to the model   {model_calls}"
        f"\nsaved in the session {session.events[0].content.parts[0].text}"
    )


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "nothing"))
