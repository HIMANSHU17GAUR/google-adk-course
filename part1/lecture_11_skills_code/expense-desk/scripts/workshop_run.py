"""The agent gets a room with a messy file. It looks, writes a program, tests it, and repairs it."""

import asyncio
import csv
import io
from pathlib import Path

from google.adk.agents import Agent
from google.adk.tools.environment import EnvironmentToolset

from scripts.helper import ask, short
from workshop.docker_room import DockerRoom

TASK = """The file card_report.csv comes from our bank, and it is messy. Please write a program clean.py. It makes
the file clean.csv with the columns date, shop, euros. The date looks like 2027-01-31, the euros like 1234.50.
Run it, and check the result with a second look at both files. Then tell me in two short sentences what you did."""


async def main():
    room = DockerRoom([Path("workshop/card_report.csv")])
    agent = Agent(name="worker", model="gemini-3.8-flash", tools=[EnvironmentToolset(environment=room)],
                  instruction="You work in a small Linux room with Python. Keep it simple.")
    result = await ask(agent, TASK)
    for number, call in enumerate(result.calls, 1):
        print(f"{number:>2}. {short(call)[:110]}")
    print("agent:", result.text.strip())
    clean = (await room.read_file("clean.csv")).decode()
    rows = list(csv.DictReader(io.StringIO(clean)))
    print(f"we check: {len(rows)} lines, together {sum(float(row['euros']) for row in rows):.2f} euros")
    Path("workshop/clean.csv").write_text(clean)
    Path("workshop/clean.py").write_bytes(await room.read_file("clean.py"))
    await room.close()


if __name__ == "__main__":
    asyncio.run(main())
