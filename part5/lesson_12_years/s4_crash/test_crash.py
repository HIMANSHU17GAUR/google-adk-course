"""The most important promise: what was saved comes back."""

import psycopg
import pytest
from backups import DIARY, KEEP_DIARY, MAIN
from backups import copy, dump, from_diary, from_dump
from box import URL, crash, new_folder, start, stop


@pytest.mark.parametrize(
    "backup, restore", [(dump, from_dump), (copy, from_diary)]
)
def test_what_was_in_the_backup_comes_back(backup, restore):
    DIARY.mkdir(parents=True, exist_ok=True)
    for page in DIARY.iterdir():
        page.unlink()
    new_folder(MAIN, KEEP_DIARY if backup is copy else "")
    start(MAIN)
    with psycopg.connect(URL) as db:
        db.execute("CREATE TABLE bookings (id int)")
        db.execute("INSERT INTO bookings VALUES (1), (2)")
    backup()
    crash(MAIN)
    restore()
    with psycopg.connect(URL) as db:
        rows = db.execute("SELECT count(*) FROM bookings")
        assert rows.fetchone() == (2,)
    stop(MAIN)
