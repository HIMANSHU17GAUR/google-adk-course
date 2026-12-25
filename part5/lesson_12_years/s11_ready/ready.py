"""Is StayDesk ready? Twelve questions, twelve proofs.

python ready.py          python ready.py FOLDER_OF_AN_OLD_ONE
"""

import sys

import desk
import proofs_1 as a
import proofs_2 as b

PROOFS = {
    "chats survive a restart": a.chats_survive,
    "data changes in one step": a.one_step,
    "a repeat is done only once": a.only_once,
    "every call has a time limit": a.time_limit,
    "there is a plan B": a.plan_b,
    "we can switch it off": a.switch_off,
    "model calls are limited": b.call_limit,
    "tokens are written down": b.tokens,
    "a machine can search the logs": b.logs,
    "there is a health check": b.health,
    "the box is always the same": b.same_box,
    "tests before every release": b.tests_first,
}


def main():
    desk.start()
    good = 0
    try:
        for name, proof in PROOFS.items():
            try:
                fine, seen = "yes", proof()
            except Exception as error:
                fine = "NO"
                seen = str(error) or type(error).__name__
            good += fine == "yes"
            print(f"{fine:<4}{name:<31}{seen}", flush=True)
    finally:
        desk.kill()
    name = desk.FOLDER.resolve().name
    print(f"{good} of 12: {name}, real server, stand-in model")
    return good == len(PROOFS)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
