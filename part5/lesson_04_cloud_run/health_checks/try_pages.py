"""Asks both pages: first without the database, then with it.

No server, no model and no cloud. A stand-in browser asks.
"""

import sqlite3
from contextlib import closing

from fastapi.testclient import TestClient
from pages import DB, app

browser = TestClient(app)


def ask(when):
    alive = browser.get("/alive").status_code
    ready = browser.get("/ready").status_code
    print(f"{when:<21} alive: {alive}   ready: {ready}")


if __name__ == "__main__":
    DB.unlink(missing_ok=True)
    ask("without the database:")
    with closing(sqlite3.connect(DB)) as db:
        db.execute("CREATE TABLE room_types (id TEXT PRIMARY KEY)")
    ask("with the database:")
