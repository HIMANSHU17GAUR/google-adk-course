"""Failure 1: the server restarts and the conversation is gone."""
import asyncio
import sys

from common import ask

FIRST = "Hi, I am Priya. I am travelling with my dog, and I need a quiet room."
SECOND = "What did I tell you about my trip?"


async def main():
    for text in ([FIRST, SECOND] if "together" in sys.argv else [SECOND]):
        answer, _, _ = await ask("priya", text)
        print(f"Priya:    {text}\nStayDesk: {answer}\n")

asyncio.run(main())
