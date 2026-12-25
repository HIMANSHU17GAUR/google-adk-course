"""Is this postmortem finished, fair, and true?

python check.py postmortem.md      python check.py template.md
"""

import re
import sys
from pathlib import Path

from timeline import numbers, read

BLAME = r"\b(fault|careless|stupid|forgot|should have known)\b"
ACTION = r"^\| [^|]+ \| [^|]+ \| (\d{4}-\d\d-\d\d) \|$"


def parts(text):
    """The text below each heading."""
    pieces = re.split(r"^## (.+)$", text, flags=re.M)
    return dict(zip(pieces[1::2], pieces[2::2]))


def check(text, wanted):
    """Pairs: the question, and is it true?"""
    page, form = parts(text), parts(wanted)
    minutes = numbers(read())["guests had no answer"]
    actions = re.findall(ACTION, text, flags=re.M)
    why = page.get("Why it could happen", "")
    return [
        ("every part is there", set(form) <= set(page)),
        (
            "every part is filled in",
            all(page.get(key, "") != form[key] for key in form),
        ),
        ("the minutes are right", f"{minutes} minutes" in text),
        ("it asks why three times", why.count("Why") >= 3),
        ("each change has a person and a day", len(actions) >= 2),
        ("no words of blame", not re.search(BLAME, text, re.I)),
    ]


if __name__ == "__main__":
    file = Path(sys.argv[1])
    form = Path("template.md").read_text()
    found = check(file.read_text(), form)
    print(file.name)
    for question, fine in found:
        print(f"  {'ok ' if fine else 'NO '} {question}")
    sys.exit(0 if all(fine for _, fine in found) else 1)
