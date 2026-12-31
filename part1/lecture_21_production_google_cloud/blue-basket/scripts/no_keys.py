"""The proof: nothing in our files looks like a key."""

import re
import subprocess
import sys

KEY = re.compile(r"AIza[0-9A-Za-z_-]{35}|AQ\.[0-9A-Za-z_-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY|\"private_key\"")
SKIP = (".venv/", ".git/", "uv.lock", "scripts/no_keys.py")
found = subprocess.run(["find", ".", "-type", "f", "-size", "-1000k"], capture_output=True, text=True)
bad = []
for name in found.stdout.splitlines():
    if not any(s in name for s in SKIP):
        with open(name, errors="ignore") as f:
            if KEY.search(f.read()):
                bad.append(name)
print("\n".join(f"looks like a key: {b}" for b in bad) or "no key found")
sys.exit(1 if bad else 0)
