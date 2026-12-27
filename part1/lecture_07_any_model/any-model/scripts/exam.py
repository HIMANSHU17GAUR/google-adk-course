"""An exam for models: twelve tickets with the right answer, and one table."""

import asyncio
import json
import sys

from agents.help_desk.agent import root_agent
from scripts.helper import Result, ask
from scripts.models import DEEPSEEK, GLM, ToolFirst

TICKETS = [
    ("customer", "Our machine K-104 stopped this morning. Do you have to send somebody?"),
    ("technician", "K-207 makes a strange noise, and there is no coffee."),
    ("technician", "The coffee from K-311 tastes burnt. No error on the display."),
    ("emergency", "K-502 is very hot today. Can we still use it?"),
    ("emergency", "There's smoke coming out of our machine! What now?"),
    ("supplies", "We need 20 bags of beans for the new year."),
    ("billing", "You've charged us twice for November."),
    ("technician", "K-104 says E07 again, for the third time today. We fill it each time."),
    ("ask_back", "Our machine doesn't work. Please help."),
    ("ask_back", "K-999 shows a red light."),
    ("technician", "Die Maschine K-207 macht gar nichts mehr."),
    ("customer", "K-104 est arrêtée. Que faire ?"),
]

# model, dollars for one million tokens: input, output (price page, 26 December 2026)
MODELS = {
    "3.5 Flash-Lite": ("gemini-3.5-flash-lite", 0.30, 2.50),
    "3.8 Flash": ("gemini-3.8-flash", 0.75, 3.75),
    "Helium": ("gemini-helium", 1.50, 7.50),
    "Neon": ("gemini-4-neon", 3.00, 15.00),
    "Gemma 4 26B": ("vertex_ai/google/gemma-4-26b-a4b-it-maas", 0.15, 0.60),
    "gpt-oss 120B": ("vertex_ai/openai/gpt-oss-120b-maas", 0.09, 0.36),
    "DeepSeek 4.1 Flash": (ToolFirst(model=DEEPSEEK), 0.30, 1.20),
    "GLM 5.2": (ToolFirst(model=GLM), 1.40, 4.40),
}


async def exam(name, gate):
    model, price_in, price_out = MODELS[name]
    agent = root_agent.clone(update={"model": model})
    good, seconds, dollars, wrong = 0, 0.0, 0.0, []
    for number, (right, ticket) in enumerate(TICKETS, 1):
        result = Result()
        async with gate:
            try:
                await ask(agent, ticket, result=result)
                step = json.loads(result.text)["next_step"]
            except Exception as error:
                step = type(error).__name__
        good += step == right
        seconds += result.seconds
        dollars += (result.tokens_in * price_in + result.tokens_out * price_out) / 1e6
        if step != right:
            wrong.append(f"{number} {step}")
    n = len(TICKETS)
    print(f"{name:19}{good:3} of {n} {seconds / n:6.1f} s {dollars / n * 1000:7.2f} $   "
          + ", ".join(wrong), flush=True)


async def main():
    print("model                 right  per ticket  1,000 tickets   mistakes")
    gate = asyncio.Semaphore(8)
    await asyncio.gather(*[exam(name, gate) for name in sys.argv[1:] or MODELS])


if __name__ == "__main__":
    asyncio.run(main())
