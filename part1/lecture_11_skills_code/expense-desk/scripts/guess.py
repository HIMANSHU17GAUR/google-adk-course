"""Can a model add up 40 receipts? First in its head, then with code."""

import asyncio
import random
import re
import time

from google.adk.agents import Agent
from google.adk.code_executors import BuiltInCodeExecutor

from scripts.helper import ask

random.seed(7)
RECEIPTS = [round(random.uniform(2, 180), 2) for _ in range(40)]
RIGHT = round(sum(RECEIPTS), 2)
QUESTION = "Add these receipts: " + " + ".join(f"{euros:.2f}" for euros in RECEIPTS)


async def main():
    print("the right sum:", RIGHT)
    for title, model, more in (
            ("small model, in its head", "gemini-3.5-flash-lite", {}),
            ("bigger model, in its head", "gemini-3.8-flash", {}),
            ("small model, with code", "gemini-3.5-flash-lite", {"code_executor": BuiltInCodeExecutor()})):
        agent = Agent(name="adder", model=model, instruction="Answer only with the number.", **more)
        print(f"\n{title}")
        for _ in range(4):
            start = time.time()
            text = (await ask(agent, QUESTION)).text
            found = float(re.findall(r"\d[\d,]*\.?\d*", text)[-1].replace(",", ""))
            wrong = "right" if found == RIGHT else f"wrong by {found - RIGHT:+.2f} euros"
            print(f"  {found:>8.2f}  {time.time() - start:4.1f} seconds  {wrong}")


if __name__ == "__main__":
    asyncio.run(main())
