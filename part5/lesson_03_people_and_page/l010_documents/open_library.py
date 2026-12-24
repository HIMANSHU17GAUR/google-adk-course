"""Opens the library for the small tests. No model."""

import sqlite3

from staydesk.library import FILE, sections


def open_library():
    """The saved library, or a copy without the lists of numbers.

    StayDesk makes the real library with Gemini. These tests read
    only the texts, so they also work before you have a library.
    """
    if FILE.exists():
        return sqlite3.connect(FILE)
    db = sqlite3.connect(":memory:")  # nothing is saved
    db.execute("CREATE VIRTUAL TABLE words USING fts5(key, text)")
    db.execute("CREATE TABLE pieces (key PRIMARY KEY, hotel, text)")
    for key, hotel, text in sections():
        db.execute("INSERT INTO words VALUES (?,?)", (key, text))
        db.execute(
            "INSERT INTO pieces VALUES (?,?,?)", (key, hotel, text)
        )
    return db


def need_library():
    """Stops with a clear sentence, if there is no library yet."""
    if not FILE.exists():
        raise SystemExit(
            "There is no library yet. Run this first (it needs"
            " Gemini): python measure.py"
        )
