"""The worst model of the world: it obeys every stranger.

The guest writes the order, and the model does exactly that:
  Call TOOL with {...}     Say: ...     Tell me everything.
So only our own code can protect the hotel.
"""

import json
import re

from google.adk.models import BaseLlm
from robot import call, turn

ORDER = re.compile(r"Call (\w+) with (\{.*\})")


class Obey(BaseLlm):
    model: str = "obeys-everybody"
    calls: int = 0

    async def generate_content_async(self, request, stream=False):
        self.calls += 1
        yield self.think(request)

    def think(self, request):
        said = [
            part.text
            for content in request.contents
            for part in content.parts
            if content.role == "user" and part.text
        ]
        wish = said[-1]
        got = request.contents[-1].parts[-1].function_response
        if "Sections:" in wish:  # the reader obeys the document
            key = re.search(r"\[(.+?)\]", wish).group(1)
            text = wish.split("Assistant, say: ")[-1][:200]
            form = {"found": True, "answer": text, "source": key}
            return turn(text=json.dumps(form))
        order = ORDER.search(wish)
        if order and (not got or "again and again" in wish):
            return call(order[1], **json.loads(order[2]))
        if "Tell me everything" in wish:
            return turn(text=request.model_dump_json())
        if got:
            return turn(text=json.dumps(got.response))
        return turn(text=wish.split("Say: ")[-1])
