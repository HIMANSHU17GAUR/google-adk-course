"""All settings in one place. A wrong setting stops the start, not the first customer."""

import os

ALWAYS = {
    "DATABASE": "Where are the chats? For example: sqlite+aiosqlite:///chats.db",
    "LOGIN": "Who checks the login? company, or test on your own laptop",
}
CLOUD = {
    "GOOGLE_CLOUD_PROJECT": "Which project pays for the model?",
    "GOOGLE_CLOUD_LOCATION": "Where does the model run? For example: global, eu or us",
}
COMPANY = {
    "LOGIN_KEYS": "Where are the public keys of the company login?",
    "LOGIN_ISSUER": "Who writes the letters?",
    "LOGIN_AUDIENCE": "For whom are the letters? The name of this program",
}


def read() -> dict:
    needed = dict(ALWAYS)
    if os.getenv("MODEL", "gemini").startswith("gemini"):
        needed |= CLOUD  # a model in the house needs no project
    if os.getenv("LOGIN") == "company":
        needed |= COMPANY
    missing = [f"  {name}: {why}" for name, why in needed.items() if not os.getenv(name)]
    if missing:
        raise SystemExit("I can't start. These settings are missing:\n" + "\n".join(missing))
    if os.environ["LOGIN"] == "test" and os.getenv("PLACE", "laptop") != "laptop":
        raise SystemExit(f"I can't start. LOGIN=test is only for a laptop, and this is: {os.environ['PLACE']}")
    return {name: os.environ[name] for name in needed} | {"CALLS": int(os.getenv("CALLS", "200"))}
