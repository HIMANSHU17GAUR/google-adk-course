"""A door that knows more than one key.

keys.json has a name and a fingerprint (hash) for each key. The
server never stores the key itself, and it reads the file at
each request: so a new key works without a restart.
"""

import hashlib
import json
from collections import Counter
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException

FILE = Path("keys.json")
app = FastAPI()
used = Counter()  # which key was used, and by whom?


def fingerprint(key):
    return hashlib.sha256(key.encode()).hexdigest()


def save_keys(**keys):
    """All keys that open the door now, for example
    save_keys(december="...", january="...")"""
    prints = {name: fingerprint(k) for name, k in keys.items()}
    new = FILE.with_suffix(".new")
    new.write_text(json.dumps(prints))
    new.replace(FILE)  # in one step: nobody reads half a file


def name_of(key):
    """Which key is this? None: a stranger."""
    print_of_key = fingerprint(key)
    for name, known in json.loads(FILE.read_text()).items():
        if known == print_of_key:
            return name
    return None


@app.get("/rooms")
def rooms(x_key: str = Header(), x_page: str = Header()):
    name = name_of(x_key)
    if not name:
        raise HTTPException(401, "This key is not valid.")
    used[name, x_page] += 1  # the name, never the key
    return {"free": 2}
