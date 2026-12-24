"""An example: two small pages for the health checks of Cloud Run.

StayDesk does not have them yet. Start the server like this:
    uvicorn pages:app --port 8081
"""

import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException

DB = Path(__file__).with_name("example.db")
app = FastAPI()


@app.get("/alive")
def alive():
    """Is this copy still able to answer at all?"""
    return {"ok": True}


@app.get("/ready")
def ready():
    """Can this copy help a guest right now?"""
    try:
        with closing(sqlite3.connect(DB)) as db:
            db.execute("SELECT 1 FROM room_types LIMIT 1")
    except sqlite3.Error:
        raise HTTPException(503, "no database")
    return {"ok": True}
