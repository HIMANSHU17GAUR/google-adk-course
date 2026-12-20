"""Find long-lived secrets that should not be in a project:
service account key files, private keys, API keys, and
passwords in config files. Run it before every commit.

    python find_keys.py .        scan a folder
    python find_keys.py --demo   scan a made-up leaky project
    python find_keys.py --files a.py b.env   (git hook)
"""
import json
import re
import sys
import tempfile
from pathlib import Path

API_KEY = re.compile(r"AIza[0-9A-Za-z_-]{35}")
PRIVATE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")
PASSWORD = re.compile(r"(?im)^\s*\w*(password|secret|token"
                      r"|api_?key)\w*\s*[=:]\s*\S{6,}")
CONFIG = {".env", ".ini", ".cfg", ".yaml", ".yml", ".toml"}
SKIP = {".git", ".venv", "__pycache__", "node_modules"}


def is_key_file(text):
    try:
        kind = json.loads(text).get("type")
    except (ValueError, AttributeError):
        return False
    return kind == "service_account"


def scan_file(path):
    text = path.read_text(errors="ignore")
    found = []
    if path.suffix == ".json" and is_key_file(text):
        found.append("service account KEY FILE")
    if PRIVATE.search(text):
        found.append("private key")
    if API_KEY.search(text):
        found.append("Google API key")
    config = path.suffix in CONFIG or path.name in CONFIG
    if config and PASSWORD.search(text):
        found.append("key or password in config")
    return found


def scan(root):
    hits = 0
    for path in sorted(Path(root).rglob("*")):
        if SKIP & set(path.parts) or not path.is_file():
            continue
        for what in scan_file(path):
            hits += 1
            where = path.relative_to(root)
            print(f"  FOUND {what:<26} {where}")
    print(f"{hits} finding(s)")
    return hits


def leaky_project(root):
    """A made-up project with the classic mistakes. The fake
    values are built here, so this file holds none."""
    root = Path(root)
    (root / "agent").mkdir()
    pem = "-----BEGIN " + "PRIVATE KEY-----\n" + "x" * 40
    key = {"type": "service_account", "project_id": "demo",
           "private_key": pem + "\n-----END PRIVATE KEY-----",
           "client_email": "agent@demo.example"}
    (root / "agent/sa-key.json").write_text(json.dumps(key))
    (root / ".env").write_text(
        "SUPPLIER_PASSWORD=" + "k1tchen" + "pro2026\n")
    (root / "agent/tools.py").write_text(
        'MAPS_KEY = "AIza' + "Q" * 35 + '"\n')
    (root / "agent/agent.py").write_text(
        'MODEL = "gemini-3.5-flash"\n')


if __name__ == "__main__":
    if sys.argv[1:2] == ["--files"]:          # git hook
        hits = 0
        for name in sys.argv[2:]:
            for what in scan_file(Path(name)):
                print(f"  BLOCKED {what}: {name}")
                hits += 1
        sys.exit(1 if hits else 0)
    if sys.argv[1:] == ["--demo"]:
        with tempfile.TemporaryDirectory() as tmp:
            leaky_project(tmp)
            print("a made-up project, classic mistakes:")
            scan(tmp)
    else:
        root = sys.argv[1] if sys.argv[1:] else "."
        print(f"scanning {root}")
        sys.exit(1 if scan(root) else 0)
