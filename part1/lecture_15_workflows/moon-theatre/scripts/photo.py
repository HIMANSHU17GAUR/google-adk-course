"""The same plan, but the invoice comes as a photo, with a bit of coffee on it."""

import asyncio
from pathlib import Path

from google.genai import types

from agents.invoices.graph import one_invoice
from scripts.helper import Desk

PHOTO = Path("data/photo.jpg").read_bytes()


async def main():
    message = types.UserContent([types.Part.from_bytes(data=PHOTO, mime_type="image/jpeg")])
    result = await Desk(one_invoice, show=True).send(message)
    print(f"\n{result.tokens} tokens")


asyncio.run(main())
