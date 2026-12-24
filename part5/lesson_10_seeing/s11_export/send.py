"""One variable, and three kinds of evidence leave StayDesk."""

import os
import subprocess
import sys

from door import DOORS, PORT, close, open_door, parts

HOME = f"http://127.0.0.1:{PORT}"
WHAT = ("spans", "metrics", "log records")


def answer_once(**more):
    """StayDesk is a second process. What comes to our door?"""
    door = open_door()
    env = {**os.environ, "OTEL_SERVICE_NAME": "staydesk", **more}
    subprocess.run(
        [sys.executable, "staydesk_once.py"], env=env, check=True
    )
    return close(door)


if __name__ == "__main__":
    print("stand-in model; one answer of StayDesk")
    print("no address set:   ", len(answer_once()), "visits")
    visits = answer_once(OTEL_EXPORTER_OTLP_ENDPOINT=HOME)
    print("one address set:  ", len(visits), "visits")
    for path, what in zip(DOORS, WHAT):
        for text in [t for p, t in visits if p == path]:
            count = len(parts(path, text))
            print(f"  {path:<14}{count:>3} {what}")
    seen = any(b"asha" in text.lower() for _, text in visits)
    print("her name is in it:", "yes" if seen else "no")
