"""All settings in one place. A wrong setting stops the start, not the first customer."""

import os

NEEDED = {
    "GOOGLE_CLOUD_PROJECT": "Which project pays for the model?",
    "GOOGLE_CLOUD_LOCATION": "Where does the model run? For example: global",
    "DATABASE": "Where are the chats? For example: sqlite+aiosqlite:///chats.db",
    "LOGIN": "Who checks the login? iap, or test on your own laptop",
}


def read() -> dict:
    missing = [f"  {name}: {why}" for name, why in NEEDED.items() if not os.getenv(name)]
    if missing:
        raise SystemExit("I can't start. These settings are missing:\n" + "\n".join(missing))
    if os.environ["LOGIN"] == "test" and os.getenv("K_SERVICE"):  # Cloud Run sets K_SERVICE
        raise SystemExit("I can't start. LOGIN=test is only for a laptop, and this is Cloud Run.")
    return {name: os.environ[name] for name in NEEDED} | {"CALLS": int(os.getenv("CALLS", "200"))}
