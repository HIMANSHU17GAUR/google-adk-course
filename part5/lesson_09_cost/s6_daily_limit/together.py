"""One guest sends 40 messages in the same moment.

python together.py
"""

import asyncio

from desk import ask, open_desk
from limit import SORRY, DailyLimit


async def rush(take):
    limit = DailyLimit(limit=5.0, take=take)
    runner = open_desk(limit)
    said = await asyncio.gather(
        *(ask(runner, "robot", f"chat-{n}") for n in range(40))
    )
    spent = limit.db.execute("SELECT cents FROM spent").fetchone()
    return len(said) - said.count(SORRY), spent[0]


async def main():
    print("40 messages at once, stand-in model, limit 5 cents")
    print("before a call we         answered   cents")
    for name, take in (
        ("only look", 0.0),
        ("put aside 1 cent", 1.0),
    ):
        answered, spent = await rush(take)
        print(f"{name:<25}{answered:>8}{spent:>8.2f}")


if __name__ == "__main__":
    asyncio.run(main())
