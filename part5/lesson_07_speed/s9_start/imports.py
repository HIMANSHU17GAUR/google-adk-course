"""Which library makes the start of the program slow?"""

import subprocess
import sys
from collections import Counter
from statistics import median


def package(name):
    """google.adk.runners belongs to google.adk."""
    parts = name.strip().split(".")
    count = 2 if parts[0] == "google" else 1
    return ".".join(parts[:count])


def one_start():
    """Milliseconds for each package, measured by Python."""
    result = subprocess.run(
        [sys.executable, "-X", "importtime", "program.py"],
        capture_output=True,
        text=True,
    )
    found = Counter()
    for line in result.stderr.splitlines()[1:]:
        own, _, name = line[12:].split("|")
        found[package(name)] += int(own) / 1000
    return found


def main():
    one_start()  # warm up the disk, not counted
    starts = [one_start() for _ in range(3)]
    total = median(sum(s.values()) for s in starts)
    names = starts[0]
    middle = {n: median(s[n] for s in starts) for n in names}
    top = sorted(middle, key=middle.get, reverse=True)[:5]
    print(f"all imports together: {total:,.0f} ms")
    for name in top:
        print(f"{name:<16}{middle[name]:>6,.0f} ms")


if __name__ == "__main__":
    main()
