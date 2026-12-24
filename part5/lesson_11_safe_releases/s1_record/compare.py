"""What is different between two versions?

python compare.py v1 v2
"""

import json
import sys
from pathlib import Path


def load(name):
    return json.loads(Path("records", f"{name}.json").read_text())


def changed(old, new):
    """The names of all parts that are not the same."""
    return [part for part in new if old.get(part) != new[part]]


def main(a, b):
    old, new = load(a), load(b)
    different = changed(old, new)
    print(f"{'':<16}{a:<29}{b}")
    for part, value in new.items():
        if part in different:
            print(f"{part:<16}{old[part]:<29}{value}")
        else:
            print(f"{part:<16}the same")
    print(f"{len(different)} of {len(new)} parts are different")


if __name__ == "__main__":
    main(*sys.argv[1:])
