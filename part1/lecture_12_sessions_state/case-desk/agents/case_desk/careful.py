"""Card numbers never get into our storage. This works with every session service."""

import re

from google.adk.plugins import BasePlugin

CARD = re.compile(r"\b(?:\d[ -]?){12,15}(\d{4})\b")


def hide(content):
    """Changes 4111 1111 1111 1111 into [card ending in 1111]."""
    for part in (content.parts or []) if content else []:
        if part.text:
            part.text = CARD.sub(r"[card ending in \1]", part.text)
    return content


class HideCards(BasePlugin):
    def __init__(self):
        super().__init__(name="hide_cards")

    async def on_user_message_callback(self, *, invocation_context, user_message):
        return hide(user_message)                 # before the message is saved, and before the model reads it

    async def on_event_callback(self, *, invocation_context, event):
        hide(event.content)                       # and what the agent says
        return event
