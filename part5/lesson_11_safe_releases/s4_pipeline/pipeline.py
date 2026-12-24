"""Our pipeline on the laptop. It stops at the first red step.

python pipeline.py
"""

import subprocess
import sys
import time

STEPS = ("lint", "tests", "gate", "tag")


def run(step):
    """Exit code 0 means: green. The last line is the news."""
    start = time.perf_counter()
    done = subprocess.run(
        ["bash", "steps.sh", step],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    seconds = time.perf_counter() - start
    lines = done.stdout.strip().splitlines() or ["(no words)"]
    return done.returncode == 0, seconds, lines


def main():
    for place, step in enumerate(STEPS):
        green, seconds, lines = run(step)
        light = "green" if green else "RED"
        print(
            f"{step:<7}{light:<7}{seconds:>4.1f} s  {lines[-1]}"
        )
        if not green:
            for line in lines[:-1]:
                if line.startswith(("FAILED", "broken", "F")):
                    print(f"{'':<14}{line[:66]}")
            left = ", ".join(STEPS[place + 1 :])
            print(f"not started: {left}. No new version.")
            return False
    print("The gate used a stand-in model, not Gemini.")
    print("All green. This version may go to the cloud.")
    return True


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
