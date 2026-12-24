"""The same loose file, installed on three days. The same box?

python three_days.py        uv only plans, it installs nothing
"""

import re
import subprocess

DAYS = ("2026-09-01", "2026-12-01", "2026-12-24")
WATCH = ("google-adk", "google-genai", "fastapi", "pydantic")


def plan(day):
    """All packages that uv would install on this day."""
    ask = "uv pip compile requirements.in --python-version 3.13"
    ask += f" --no-annotate --exclude-newer {day}"
    done = subprocess.run(
        ask.split(), capture_output=True, text=True, check=True
    )
    return dict(re.findall(r"^(\S+)==(\S+)$", done.stdout, re.M))


def row(name, cells):
    print(
        f"{name:<19}" + "".join(f"{cell:>13}" for cell in cells)
    )


def main():
    boxes = [plan(day) for day in DAYS]
    first = boxes[0]
    print("requirements.in has 4 names, and no version")
    row("installed on", DAYS)
    row("packages in all", [len(box) for box in boxes])
    for name in WATCH:
        row(name, [box[name] for box in boxes])
    other = [
        sum(first.get(name) != box[name] for name in box)
        for box in boxes
    ]
    row("not as on day one", other)


if __name__ == "__main__":
    main()
