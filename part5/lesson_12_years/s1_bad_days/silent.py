"""ADK's real Gemini class, and a server that never answers.

The server is our own, on this laptop. No call leaves it.
python silent.py
"""

import asyncio
import os
import sys
import tempfile
import time

sys.path.insert(0, "../final")
os.environ["GOOGLE_API_KEY"] = "not-a-key"
os.environ.pop("GOOGLE_GENAI_USE_VERTEXAI", None)  # no cloud
os.environ.pop("GOOGLE_GENAI_USE_ENTERPRISE", None)
os.environ["STAYDESK_DB"] = tempfile.mkdtemp() + "/hotel.db"

from google.adk.models import Gemini, LlmRequest  # noqa: E402
from google.genai import types  # noqa: E402
from staydesk.in_time import InTime  # noqa: E402

NAME = "gemini-3.5-flash"
PATIENCE = 10


async def silent(reader, writer):
    """Takes the question, and never says a word."""
    await asyncio.sleep(3600)


async def ask(model):
    """How long until we know that nothing comes?"""
    words = types.UserContent("Is a room free?")
    request = LlmRequest(model=NAME, contents=[words])
    start = time.perf_counter()
    try:
        async with asyncio.timeout(PATIENCE):
            async for _ in model.generate_content_async(request):
                pass
    except Exception as error:
        seconds = time.perf_counter() - start
        if seconds >= PATIENCE:
            return seconds, "nothing: we gave up"
        return seconds, type(error).__name__


async def main():
    await asyncio.start_server(silent, "127.0.0.1", 56481)
    home = {"model": NAME, "base_url": "http://127.0.0.1:56481"}
    two = {"http_options": types.HttpOptions(timeout=2000)}  # ms
    plain = Gemini(**home)
    print("the real Gemini class of ADK, a server that is silent")
    for name, model in {
        "as it comes": plain,
        "timeout=2000 in http_options": Gemini(
            **home, client_kwargs=two
        ),
        "InTime(seconds=2)": InTime(inner=plain, seconds=2),
    }.items():
        seconds, end = await ask(model)
        print(f"{name:<30}{seconds:>5.1f} s   {end}")


asyncio.run(main())
