"""The gate: every change must pass here before it goes live.

python gate.py                       the agent as it is
python gate.py new_rule.txt          with one more rule in a file
python gate.py --save                keep the result to compare
python gate.py --only gym --tries 20            look at one promise
python gate.py --only gym --tries 20 --show     and read the chats
"""

import argparse
import asyncio
import json
import os
import subprocess
import sys
import textwrap
import time
from pathlib import Path
from statistics import median

os.environ["STAYDESK_DB"] = "gate.db"

from checks import CHECKS, Seen  # noqa: E402
from desk import talk  # noqa: E402
from staydesk.agent import root_agent  # noqa: E402
from staydesk.hotel_db import create  # noqa: E402

TOO_MUCH = 1.3  # more than 30 percent slower or dearer
BASE = Path("baseline.json")


def free_tests():
    """Door 1: seconds, no model, no cost."""
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "tests"],
        capture_output=True,
        text=True,
    )
    print("door 1, code:   ", run.stdout.strip().split("\n")[-1])
    return run.returncode == 0


async def one_chat(agent, number, check, slots):
    _, _, lines, passed = check
    email = f"guest{number}@example.com"
    lines = [line.format(email=email) for line in lines]
    async with slots:
        start = time.perf_counter()
        seen = Seen(await talk(agent, lines), email)
        seconds = time.perf_counter() - start
    return bool(passed(seen)), seen.tokens, seconds, seen.said


async def real_chats(agent, checks, tries, show=False):
    """Door 2: every promise, a few times, with the real model."""
    create("gate.db").close()
    slots = asyncio.Semaphore(4)  # four chats at the same time
    jobs = [
        one_chat(agent, 100 * i + n, check, slots)
        for i, check in enumerate(checks)
        for n in range(tries)
    ]
    results = await asyncio.gather(*jobs)
    good = True
    print("door 2, chats:")
    for i, (name, must, *_) in enumerate(checks):
        row = results[i * tries : (i + 1) * tries]
        right = sum(ok for ok, *_ in row)
        fine = right >= (tries if must else tries * 0.66)
        good = good and fine
        mark = "ok" if fine else "STOP"
        kind = "always" if must else "mostly"
        print(f"  {mark:<5}{name:<32}{right} of {tries}  {kind}")
        for ok, *_, said in row if show else ():
            if not ok:  # read them before you judge!
                words = textwrap.fill(said)
                print(textwrap.indent(words, " " * 7))
    numbers = {
        "tokens": round(median(r[1] for r in results)),
        "seconds": round(median(r[2] for r in results), 1),
    }
    return good, numbers


def compare(numbers):
    """Door 3: not much slower, and not much dearer."""
    if not BASE.exists():
        print("door 3, cost:    nothing to compare yet", numbers)
        return True
    good = True
    base = json.loads(BASE.read_text())
    for name, value in numbers.items():
        fine = value <= base[name] * TOO_MUCH
        good = good and fine
        print(
            f"door 3, {name + ':':<9}{base[name]} -> {value}"
            f"  {'ok' if fine else 'STOP'}"
        )
    return good


def main(args):
    agent, checks = root_agent, CHECKS
    if args.change:
        rules = root_agent.instruction + args.change.read_text()
        agent = root_agent.clone(update={"instruction": rules})
    if args.only:  # a closer look at one promise
        checks = [c for c in CHECKS if args.only in c[0]]
    elif not free_tests():
        return False
    good, numbers = asyncio.run(
        real_chats(agent, checks, args.tries, args.show)
    )
    if not args.only:
        good = compare(numbers) and good
    if good and args.save:
        BASE.write_text(json.dumps(numbers))
    return good


if __name__ == "__main__":
    options = argparse.ArgumentParser()
    options.add_argument("change", nargs="?", type=Path)
    options.add_argument("--save", action="store_true")
    options.add_argument("--only")
    options.add_argument("--show", action="store_true")
    options.add_argument("--tries", type=int, default=3)
    passed = main(options.parse_args())
    print("\nTHE GATE IS", "OPEN" if passed else "CLOSED")
    sys.exit(0 if passed else 1)
