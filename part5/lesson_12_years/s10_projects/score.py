"""Scores a project folder: is it ready to be shown?

python score.py ../final
0 = not there, 1 = there but thin, 2 = there and useful.
It reads files only. It cannot see if your idea is good.
"""

import re
import sys
from pathlib import Path

NOT_OURS = {".venv", ".git", ".pytest_cache", "node_modules"}


def text(folder, *names):
    """The text of all these files together."""
    found = [p for n in names for p in folder.rglob(n)]
    return "\n".join(
        p.read_text(errors="ignore")
        for p in found
        if p.is_file() and not NOT_OURS & set(p.parts)
    )


def score(folder):
    """What we look at, what is useful, and did we find it?"""
    code = text(folder, "*.py")
    tests = len(re.findall(r"def test_", code))
    box = text(folder, "Dockerfile")
    readme = text(folder, "README.md")
    runbook = text(folder, "RUNBOOK.md")
    backup = text(folder, "BACKUP.md")
    limits = [  # a timeout of SQLite does not count here
        "max_llm_calls" in code,
        re.search(r"wait_for\(|\.timeout\(|http_options", code),
    ]
    build = text(folder, "cloudbuild.yaml", "*.yml")
    secret = r"AIza[\w-]{30}|BEGIN (RSA )?PRIVATE KEY"
    leak = re.search(secret, text(folder, "*.*"))
    return {
        "README, how to start": (readme, "```" in readme),
        "tests, five or more": (tests, tests >= 5),
        "a gate before a release": (
            text(folder, "gate.py") or build,
            "pytest" in build,
        ),
        "Dockerfile, own user": (box, "USER" in box),
        "exact versions (lock)": (
            text(folder, "requirements*"), text(folder, "*.lock")
        ),
        "limits: calls and time": (any(limits), all(limits)),
        "backup, restore tested": (
            backup,
            re.search(r"restore test\n\d{4}-", backup),
        ),
        "runbook, three problems": (
            runbook,
            runbook.count("\n## ") >= 3,
        ),
        "no secret in the files": (not leak, not leak),
    }


if __name__ == "__main__":
    total, folders = {}, [Path(name) for name in sys.argv[1:]]
    for folder in folders:
        if not folder.is_dir():  # else a typing error gets 2 points
            sys.exit(f"There is no folder {folder}")
        for name, (there, useful) in score(folder).items():
            points = 0 if not there else 2 if useful else 1
            total.setdefault(name, []).append(points)
    names = [f.resolve().name for f in folders]
    print(f"{'points':<26}", *(f"{name:>13}" for name in names))
    for name, points in total.items():
        print(f"{name:<26}", *(f"{p:>13}" for p in points))
    best = f"together, of {2 * len(total)}"
    sums = map(sum, zip(*total.values()))
    print(f"{best:<26}", *(f"{s:>13}" for s in sums))
