"""One agent for forty branches: the facts come from a database."""

import asyncio
import sqlite3

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

db = sqlite3.connect("branches.db")
db.execute("CREATE TABLE IF NOT EXISTS branches (id PRIMARY KEY, city, max_eur, boss)")
for number in range(1, 41):
    row = (number, f"City {number}", 250 * (number % 4 + 1), f"Manager {number}")
    db.execute("INSERT OR IGNORE INTO branches VALUES (?, ?, ?, ?)", row)
db.commit()


def load_branch(callback_context):
    """Runs before the agent. Reads the facts of this branch, always fresh."""
    number = callback_context.state["user:branch"]
    row = db.execute("SELECT * FROM branches WHERE id = ?", (number,)).fetchone()
    names = ("number", "city", "max_eur", "boss")
    callback_context.state["temp:facts"] = ", ".join(
        f"{name}: {value}" for name, value in zip(names, row)
    )


agent = Agent(
    name="branch_desk",
    model=MODEL,
    before_agent_callback=load_branch,
    instruction="""You help one branch of Sample Shop. The facts of this branch:
{temp:facts}
Up to max_eur, the branch pays alone. Above it, the boss must say yes.
Answer in one short sentence.""",
)


async def main():
    for number in (7, 20, 40):
        answer, _ = await ask(
            agent, "May we pay 700 EUR alone?", state={"user:branch": number}
        )
        print(number, "->", answer.strip())


asyncio.run(main())
