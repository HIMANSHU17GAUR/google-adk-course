"""Three ways to ask for the same thing: with rules, and with examples."""

import asyncio

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

TASK = "Sort the message from a supplier. Write only the label."
EXAMPLES = """

Message: Where do I see the status of our invoice BP-3102?
Label: PAY/status/normal

Message: You paid the same invoice twice!!
Label: PAY/double/urgent

Message: Our bank account is new.
Label: DATA/bank/person
"""
MESSAGES = [
    "We are waiting for 4,000 euros since October!",
    "We moved, our new address is 5 Hill Street.",
    "Is invoice NL-9021 already approved?",
]


async def main():
    for name, text in {"without examples": TASK, "with examples": TASK + EXAMPLES}.items():
        print("---", name)
        agent = Agent(name="sorter", model=MODEL, instruction=text)
        for message in MESSAGES:
            answer, _ = await ask(agent, f"Message: {message}\nLabel:")
            print(f"{answer.strip()[:60]:28} <- {message}")


asyncio.run(main())
