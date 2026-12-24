"""Many guests, one room, separate programs. Who gets it?

    python race.py careless 20       python race.py tools 20
"""
import importlib
import os
import sys
from multiprocessing import get_context
from types import SimpleNamespace

from hotel_db import create

ROUNDS = 50
os.environ["STAYDESK_DB"] = "race.db"


def guest(args):
    module, gate, n = args
    tool = importlib.import_module(module).book_room
    gate.wait()                          # everyone starts together
    session = SimpleNamespace(session=SimpleNamespace(id=f"s{n}"))
    answer = tool("seaview-family", "2027-01-08", "2027-01-10",
                  f"Guest {n}", f"g{n}@example.com", session)
    return answer["booked"]


if __name__ == "__main__":
    module, guests = sys.argv[1], int(sys.argv[2])
    context = get_context("spawn")
    sold = []
    with context.Manager() as shared, context.Pool(guests) as pool:
        for _ in range(ROUNDS):
            create("race.db").close()    # one family room again
            gate = shared.Barrier(guests)
            sold.append(sum(pool.map(
                guest, [(module, gate, n) for n in range(guests)],
                chunksize=1)))
    print(f"{module}: {ROUNDS} rounds, {guests} guests, 1 room")
    print("  sold once:          ", sold.count(1))
    print("  sold more than once:", sum(s > 1 for s in sold))
    print("  sold to nobody:     ", sold.count(0))
    print("  worst round:        ", max(sold), "guests, 1 room")
