"""A tool that gives back a picture. The model can look at it."""

import asyncio
import base64
from pathlib import Path

from google.adk.agents import Agent
from google.genai import types

from scripts.helper import ask

PHOTO = Path("data/parcel.png")


def photo_as_part(order_id: str) -> dict:
    """Shows the photo that the customer has sent for an order."""
    picture = types.Part.from_bytes(data=PHOTO.read_bytes(), mime_type="image/png")
    return {"order_id": order_id, "photo": picture}

def photo_as_text(order_id: str) -> dict:
    """Shows the photo that the customer has sent for an order."""
    return {"order_id": order_id, "photo": base64.b64encode(PHOTO.read_bytes()).decode()}


async def main():
    for tool in (photo_as_part, photo_as_text):
        agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[tool],
                      instruction="You check damaged parcels. Say what you see. Max 25 words.")
        result = await ask(agent, "Please check the photo for A-1042.")
        print(f"{tool.__name__:14} {result.tokens_in:6} tokens   {result.text.strip()[:80]}")


asyncio.run(main())
