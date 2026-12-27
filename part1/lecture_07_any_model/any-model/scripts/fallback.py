"""The first model is overloaded. What do we do?"""

import asyncio
import time

from google.adk.models import FallbackModel, Gemini
from google.genai import types

from agents.help_desk.agent import root_agent
from scripts.helper import ask

BROKEN = "http://127.0.0.1:8099"
TICKET = "K-104 shows E07. What can I do?"

no_retry = types.HttpRetryOptions(attempts=1)
three_times = types.HttpRetryOptions(attempts=3, initial_delay=1, exp_base=2, jitter=0)

MODELS = {
    "1. one model, no retry": Gemini(
        model="gemini-3.8-flash", base_url=BROKEN, retry_options=no_retry),
    "2. one model, three attempts": Gemini(
        model="gemini-3.8-flash", base_url=BROKEN, retry_options=three_times),
    "3. a second model behind it": FallbackModel(models=[
        Gemini(model="gemini-3.8-flash", base_url=BROKEN, retry_options=no_retry),
        "gemini-helium",
    ]),
}


async def main():
    for name, model in MODELS.items():
        start = time.time()
        try:
            text = (await ask(root_agent.clone(update={"model": model}), TICKET)).text
        except Exception as error:
            text = f"ERROR {getattr(error, 'code', '')} {type(error).__name__}"
        print(f"{name:30} {time.time() - start:5.1f} s  {text[:110]}")


if __name__ == "__main__":
    asyncio.run(main())
