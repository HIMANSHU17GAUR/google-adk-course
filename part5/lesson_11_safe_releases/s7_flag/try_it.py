"""We turn a switch while the server is running.

python try_it.py
"""

import os
import subprocess
import sys
import tempfile
import time

import httpx

os.environ["FLAGS_DB"] = tempfile.mkdtemp() + "/flags.db"
from flags import is_on  # noqa: E402

URL = "http://127.0.0.1:8130/ask"
TEXT = "Can I leave at 15:00?"


def ask(guest="asha"):
    form = {"guest": guest, "text": TEXT}
    return httpx.get(URL, params=form, trust_env=False).json()


def start():
    """Starts the server once. Later only the switch moves."""
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "server:app"]
        + ["--port", "8130", "--log-level", "error"]
    )
    while True:
        try:
            ask("nobody")
            return server
        except httpx.HTTPError:
            time.sleep(0.2)


def turn(percent):
    command = [sys.executable, "flags.py", "late_departure"]
    subprocess.run([*command, str(percent)], check=True)


def main():
    server = start()
    print(f"Asha asks: {TEXT}  (stand-in model)")
    print("switch    process   StayDesk says")
    for percent in (0, 100, 0):
        turn(percent)
        answer = ask()
        print(f"{percent:>4} %{answer['process']:>11}", end="   ")
        print(answer["said"])
    turn(10)
    for crowd in (100, 1000):
        guests = [f"guest-{n}" for n in range(crowd)]
        new = sum(is_on("late_departure", g) for g in guests)
        print(
            f"  10 %   {new} of {crowd} guests see the new tool"
        )
    turn(0)
    server.terminate()
    server.wait()


if __name__ == "__main__":
    main()
