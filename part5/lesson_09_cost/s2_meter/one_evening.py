"""Eight guests. Who costs what?

python one_evening.py guest      or: hotel, feature, model
"""

import asyncio
import sys

from desk import talk
from meter import Meter
from robot import CHATS

COLUMNS = ("guest", "hotel", "feature", "model")
BY = """SELECT {0}, count(*), sum(input), sum(cached),
sum(thinking), sum(answer), sum(cents)
FROM usage GROUP BY {0} ORDER BY sum(cents) DESC"""


async def main(by):
    meter = Meter()
    for chat in CHATS:
        await talk(
            meter, chat["guest"], chat["hotel"], chat["says"]
        )
    print("Stand-in model, real token counts of a shop assistant")
    print(f"{by:<18}calls   input  cached  thinking", end="")
    print("  answer  cents")
    for row in meter.db.execute(BY.format(by)):
        print("{:<18}{:>5}{:>8,}{:>8}".format(*row), end="")
        print("{:>10,}{:>8}{:>7.2f}".format(*row[4:]))


column = sys.argv[1] if sys.argv[1:] else "guest"
if column not in COLUMNS:  # never put free text into SQL
    sys.exit(f"Choose one of {COLUMNS}")
asyncio.run(main(column))
