"""Three guests, one limit: 5 cents for each guest and day.

python one_day.py
"""

import asyncio
from datetime import date

from desk import ask, open_desk
from limit import SORRY, DailyLimit

MESSAGES = {"asha": 4, "ravi": 11, "robot": 100}
NEWEST = """SELECT cents FROM spent WHERE guest = ?
ORDER BY day DESC"""


async def main():
    limit = DailyLimit()
    runner = open_desk(limit)
    print("Stand-in model, limit: 5 cents for a guest and day")
    print("day     guest   messages  answered  stopped  cents")
    for day in (5, 6):
        limit.today = lambda: date(2027, 1, day)
        for guest, count in MESSAGES.items():
            said = []
            for _ in range(count):
                said.append(await ask(runner, guest))
            stopped = said.count(SORRY)
            row = limit.db.execute(NEWEST, [guest]).fetchone()
            print(f"Jan {day}   {guest:<8}{count:>8}", end="")
            print(f"{count - stopped:>10}{stopped:>9}", end="")
            print(f"{row[0]:>7.2f}")


asyncio.run(main())
