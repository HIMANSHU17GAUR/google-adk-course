"""The same facts, written in five ways. Which can a machine read?

Cloud Run reads our output line by line. A line that is one JSON
object gets its fields. Everything else is only text. This test
uses the same rule, on the laptop.
"""

import io
import json
import logging

import as_json

FACTS = {"tool": "check_rooms", "outcome": "error", "ms": 502}


def write(formatter=None):
    """One log call with an error behind it. Returns the text."""
    paper = io.StringIO()
    out = logging.StreamHandler(paper)
    out.setFormatter(formatter)
    log = logging.Logger("staydesk")
    log.addHandler(out)
    try:
        raise TimeoutError("the database does not answer")
    except TimeoutError:
        log.exception("tool check_rooms", extra={"facts": FACTS})
    return paper.getvalue()


def has_fields(line):
    try:
        return isinstance(json.loads(line), dict)
    except ValueError:
        return False


WAYS = {
    "print(facts)": str(FACTS),
    "INFO: and then JSON": "INFO: " + json.dumps(FACTS),
    "JSON, nicely printed": json.dumps(FACTS, indent=2),
    "an error, normal text": write(),
    "an error, as_json.py": write(as_json.AsJson()),
}

if __name__ == "__main__":
    print(f"{'how we write it':<24}{'lines':>5}{'with fields':>13}")
    for name, text in WAYS.items():
        lines = text.splitlines()
        good = sum(map(has_fields, lines))
        print(f"{name:<24}{len(lines):>5}{good:>13}")
