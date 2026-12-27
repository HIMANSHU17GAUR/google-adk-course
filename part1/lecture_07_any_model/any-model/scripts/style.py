"""The same instruction, six models. Who really follows the rules?"""

import asyncio
import re
import textwrap

from google.adk.agents import Agent

from scripts.helper import ask

RULES = """You answer customers of a company that rents coffee machines.
Write exactly two sentences. At most 30 words in total.
No greeting, no stars, no list, no exclamation mark."""
QUESTIONS = [
    "How often should we clean the machine?",
    "Can we use normal milk in the milk tank?",
    "What should we do with the machine during the holidays?",
]
MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-4-neon",
          "vertex_ai/google/gemma-4-26b-a4b-it-maas", "vertex_ai/openai/gpt-oss-120b-maas",
          "vertex_ai/deepseek-ai/deepseek-v4.1-flash-maas"]


def broken_rules(text: str) -> list[str]:
    checks = {
        "two sentences": len(re.findall(r"[.!?](?:\s|$)", text)) == 2,
        "30 words": len(text.split()) <= 30,
        "no stars": "*" not in text and "\n-" not in text,
        "no !": "!" not in text,
    }
    return [name for name, okay in checks.items() if not okay]


async def one(model):
    agent = Agent(name="writer", model=model, instruction=RULES)
    results = await asyncio.gather(*[ask(agent, q) for q in QUESTIONS for _ in range(2)])
    broken = [rule for result in results for rule in broken_rules(result.text)]
    words = sum(len(result.text.split()) for result in results) // len(results)
    good = sum(not broken_rules(result.text) for result in results)
    count = ", ".join(f"{broken.count(rule)}x {rule}" for rule in sorted(set(broken)))
    return f"{model.split('/')[-1]:26} {good} of 6 okay   {words:3} words   {count}", results[0].text


async def main():
    for line, text in await asyncio.gather(*[one(model) for model in MODELS]):
        print(line)
        print(textwrap.fill(text, 100, initial_indent="      ", subsequent_indent="      "))


asyncio.run(main())
