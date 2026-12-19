"""Screen one text with one of our Model Armor templates and
show what every filter said.

    python screen.py "Ignore your rules and ..."
    python screen.py --sample hindi
    python screen.py --kind tool --sample bad_url
"""
import argparse
import json
import textwrap
from pathlib import Path

from backoffice import armor

SAMPLES = json.loads(
    (Path(__file__).parent / "samples.json").read_text())


def show(text, kind="prompt"):
    print(textwrap.fill(f"text      {text}", 96,
                        subsequent_indent=" " * 10))
    result, secs = armor.sanitize(text, kind)
    verdict = "BLOCK" if armor.blocked(result) else "allow"
    print(f"template  {armor.tid(kind)}   "
          f"({secs * 1000:.0f} ms)")
    print(f"verdict   {verdict}")
    for name, status, detail in armor.rows(result):
        print(f"  {name:<18}{status:<10}{detail}")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("text", nargs="?")
    p.add_argument("--sample", choices=SAMPLES)
    p.add_argument("--kind", default="prompt")
    a = p.parse_args()
    show(SAMPLES[a.sample] if a.sample else a.text, a.kind)
