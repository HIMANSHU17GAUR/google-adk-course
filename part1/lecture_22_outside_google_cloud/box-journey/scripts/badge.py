"""A program outside of Google Cloud fetches a badge, without a key file.
python -m scripts.badge desk-basement"""

import json
import sys
from pathlib import Path

import google.auth
import httpx
from google.auth.transport.requests import Request

letter = httpx.get("http://localhost:9000/letter", params={"name": sys.argv[1], "audience": "google-cloud"}).json()
Path("letter.txt").write_text(letter)  # in real life, your platform puts it there, and refreshes it

plan = json.loads(Path("places/login.json").read_text())
plan["token_url"] = "http://localhost:9001/v1/token"  # our imitation. Leave this line out in real life
Path("login-test.json").write_text(json.dumps(plan))

login, _ = google.auth.load_credentials_from_file("login-test.json")
try:
    login.refresh(Request())
    print("a badge:", login.token, "\nvalid until:", login.expiry.strftime("%H:%M"), "UTC")
except google.auth.exceptions.OAuthError as e:
    print("no badge:", e.args[0][:120])
