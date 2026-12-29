"""Four payments with Lena's card. uv run python -m scripts.card 1 2"""

import asyncio
import json
import sys

from agents.card.agent import root_agent
from agents.card.pattern import WEIGHTS
from scripts.helper import Desk

PAYMENTS = [                                            # and what Lena says, if somebody asks her
    ({"shop": "Bakery Korn", "euros": 12, "hour": 8}, None),
    ({"shop": "Bike shop", "euros": 390, "hour": 15}, True),
    ({"shop": "Watches Online", "euros": 480, "hour": 3, "country": "Norway"}, False),
    ({"shop": "Boat dealer", "euros": 9000, "hour": 11}, None),
]


async def main():
    print("learned: amount {1:.1f}, at night {2:.1f}, new country {3:.1f}".format(*WEIGHTS))
    for number in sys.argv[1:] or "1234":
        payment, lena = PAYMENTS[int(number) - 1]
        print("\n=====", payment["shop"], payment["euros"], "euros")
        desk = Desk(root_agent, show=True)
        result = await desk.send(json.dumps(payment))
        if result.question:
            print("Lena says", "yes." if lena else "no.")
            await desk.reply(result.question, lena)


asyncio.run(main())
