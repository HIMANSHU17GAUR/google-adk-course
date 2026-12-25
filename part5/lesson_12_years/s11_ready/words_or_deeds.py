"""readiness.py looks for words in the code. ready.py does it.
Do they agree about the old StayDesk?

python words_or_deeds.py
"""

import subprocess
import sys

START = "../../lesson_01_start/l002_checklist/readiness.py"
OLD = "../../lesson_06_state_and_data/l024_restart"


def lines_of(script):
    done = subprocess.run(
        [sys.executable, script, OLD],
        capture_output=True,
        text=True,
    )
    return done.stdout.splitlines()


def words():
    """For each of the 12 questions: yes or no."""
    cells = [line[11:].split() for line in lines_of(START)[2:]]
    return [c[0] for c in cells if c and c[0] in ("yes", "no")]


def deeds():
    """The same, and the short name of the question."""
    rows = lines_of("ready.py")[:12]
    return [(row[:4].strip().lower(), row[4:35]) for row in rows]


if __name__ == "__main__":
    print(f"{'old StayDesk, stand-in model':<33}words   deeds")
    for word, (deed, name) in zip(words(), deeds()):
        mark = "   the words were wrong" if word != deed else ""
        print(f"{name:<33}{word:<8}{deed:<3}{mark}")
