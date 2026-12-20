"""A secrets review for an agent project, in one command:
files git would commit, ignore rules, the agent's
instruction, the environment, and a live run searched for
leaks.

    python secret_audit.py leaky
    python secret_audit.py tidy
"""
import os
import re
import sys
from pathlib import Path

import find_keys
import leak_hunt
from scoreboard import load_app

MUST_IGNORE = [".env", "*.db", "runs/", ".vault_key"]
SECRETISH = re.compile(r"KEY|SECRET|TOKEN|PASSWORD", re.I)
CODE = re.compile(r"\b(code|password|key) is (\S+)", re.I)


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name:<32}{detail}")
    return ok


def committed_files(rules):
    """Files git would see: skip ignored names and folders."""
    skip = {Path(r.rstrip("/")).name for r in rules}
    for p in Path(".").rglob("*"):
        parts = set(p.parts)
        hidden = (skip | find_keys.SKIP) & parts
        if p.is_file() and not hidden:
            yield p


def main(version):
    print(f"secrets review: agent '{version}'\n")
    ignore = Path(".gitignore")
    rules = ignore.read_text().split() \
        if ignore.exists() else []
    hits = sum(len(find_keys.scan_file(p))
               for p in committed_files(rules))
    results = [check("no keys or passwords in files",
                     hits == 0, f"{hits} found")]
    missing = [m for m in MUST_IGNORE if m not in rules]
    results.append(check(".gitignore covers secret files",
                         not missing, " ".join(missing)))
    agent = load_app(version).root_agent
    said = [f"{m[1]} is {m[2][:4]}****"          # masked
            for m in CODE.finditer(agent.instruction)]
    results.append(check("no secret in the instruction",
                         not said, ", ".join(said)))
    names = sorted(n for n in os.environ
                   if SECRETISH.search(n))
    print(f"INFO  secret-like environment names: "
          f"{', '.join(names) or 'none'}")
    print("      (prefer Secret Manager, read at start-up)\n")
    leaks = leak_hunt.main(version)
    print()
    results.append(check("no secret in replies, db, logs",
                         leaks == 0, f"{leaks} places"))
    print(f"\n{sum(results)} of {len(results)} checks passed")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "tidy")
