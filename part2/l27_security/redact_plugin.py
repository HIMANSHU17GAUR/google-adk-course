"""Masks card numbers and emails before the model sees."""
import re

from google.adk.plugins.base_plugin import BasePlugin

CARD = re.compile(r"\b(?:\d[ -]?){12,15}(\d{4})\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


class RedactPlugin(BasePlugin):
    def __init__(self):
        super().__init__(name="redact")

    async def before_model_callback(self, *, callback_context,
                                    llm_request):
        for content in llm_request.contents:
            for part in content.parts or []:
                if part.text:
                    t = CARD.sub(r"[card ending \1]",
                                 part.text)
                    part.text = EMAIL.sub("[email]", t)
        last = llm_request.contents[-1].parts[0].text
        if last:
            print("MODEL SEES:", last)
        return None                       # send it on
