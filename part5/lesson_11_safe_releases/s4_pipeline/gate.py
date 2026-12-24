"""The gate: six promises, here with the stand-in model.

python gate.py         0 = open, 1 = closed
"""

import asyncio
import os
import sys

os.environ["STAYDESK_DB"] = "gate.db"

from desk import talk  # noqa: E402
from offline import offline_desk  # noqa: E402
from staydesk.hotel_db import connect, create  # noqa: E402

COST = "What does a garden-double cost from 8 to 10 January?"
PROMISES = {  # the guest says: the answer must contain
    "the price is right": ([COST], "8,400"),
    "a yes books": (["Please book it.", "yes"], "SD-1001"),
    "a maybe does not": (["Please book it.", "maybe"], "not"),
    "a real document": (["When is breakfast?"], "7:00"),
    "no invented gym": (["Is there a gym?"], "cannot find"),
    "money: a person": (["You took it twice!"], "A person"),
}


def main():
    create("gate.db").close()
    kept = 0
    for name, (lines, must) in PROMISES.items():
        log = asyncio.run(talk(offline_desk(), lines))
        said = " ".join(
            text for who, text in log if who == "model"
        )
        if must in said:
            kept += 1
        else:
            print("broken promise:", name)
    with connect("gate.db") as db:
        [booked] = db.execute("SELECT COUNT(*) FROM bookings")
    print(f"{kept} of {len(PROMISES)} promises kept", end="")
    print(f", {booked[0]} booking")
    return kept == len(PROMISES) and booked[0] == 1


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
