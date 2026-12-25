"""The kill switch: our people can turn the assistant off.

It is one row in the database, so all copies of StayDesk see it.
"""

import os
import sqlite3

from .hotel_db import connect


def kill_switch_is_on():
    """An ill database must not turn StayDesk off, too."""
    try:
        db = connect(os.environ["STAYDESK_DB"])
        row = db.execute("SELECT is_off FROM switch").fetchone()
        db.close()
        return bool(row["is_off"])
    except sqlite3.Error:
        return False


def set_kill_switch(off):
    db = connect(os.environ["STAYDESK_DB"])
    db.execute("UPDATE switch SET is_off = ?", (off,))
    db.close()
