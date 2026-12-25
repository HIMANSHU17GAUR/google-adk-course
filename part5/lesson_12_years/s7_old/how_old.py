"""Which libraries of our box are old? May we take the new one?

First ask the internet (one second), then read the answer:
uv pip list --outdated --format json > outdated.json
python how_old.py
"""

import json
from importlib.metadata import distributions
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

LOCK = Path("../final/requirements.lock").read_text()
JUMPS = ["big", "new things", "repair"]  # 3.0.0, 0.3.0, 0.0.3


def jump(have, new):
    """The first number that changed says how careful we are."""
    pairs = zip(have.split("."), new.split("."))
    for place, (a, b) in enumerate(pairs):
        if a != b:
            return JUMPS[min(place, 2)]
    return JUMPS[2]


def who_says_no(name, new):
    """Which library of our box does not accept the new one?"""
    for box in distributions():
        if f"\n{canonicalize_name(box.name)}==" not in LOCK:
            continue
        for line in box.requires or []:
            need = Requirement(line)
            extra = need.marker and "extra" in str(need.marker)
            if need.name.lower() != name or extra:
                continue
            for rule in need.specifier:
                if not rule.contains(new):
                    return f"{box.name} wants {rule}"
    return "yes"


if __name__ == "__main__":
    old = json.loads(Path("outdated.json").read_text())
    ours = [row for row in old if f"\n{row['name']}==" in LOCK]
    count = LOCK.count("==")
    print(f"{count} libraries in the box, {len(ours)} are old")
    print(f"{'library':<21}{'we have':<10}{'newest':<10}", end="")
    print(f"{'jump':<12}may we take it?")
    for row in ours:
        name, have = row["name"], row["version"]
        new = row["latest_version"]
        print(f"{name:<21}{have:<10}{new:<10}", end="")
        print(f"{jump(have, new):<12}{who_says_no(name, new)}")
