"""Two ways to make a backup, and the two ways back."""

import shutil

from box import BOX, URL, new_folder, run, start

MAIN, DIARY = BOX / "main", BOX / "diary"
KEEP_DIARY = f"""
archive_mode = on
archive_timeout = 1
archive_command = 'cp %p "{DIARY}/%f"'
"""
READ_DIARY = f"restore_command = 'cp \"{DIARY}/%f\" %p'\n"


def dump():
    """Way 1: the whole database as one file."""
    run("pg_dump", "-Fc", "-f", BOX / "new.dump", URL)
    (BOX / "new.dump").replace(BOX / "good.dump")


def from_dump():
    """An empty server, and then the file."""
    new_folder(MAIN)
    start(MAIN)
    run("pg_restore", "-d", URL, BOX / "good.dump")


def copy():
    """Way 2: a copy of all files. From now on we also keep
    every page of the diary (PostgreSQL calls it WAL)."""
    shutil.rmtree(BOX / "copy", ignore_errors=True)
    run("pg_basebackup", "-d", URL, "-D", BOX / "copy", "-cfast")


def from_diary():
    """The copy, and then the server reads the whole diary."""
    shutil.copytree(BOX / "copy", MAIN)
    MAIN.chmod(0o700)
    with open(MAIN / "postgresql.conf", "a") as file:
        file.write(READ_DIARY)
    (MAIN / "recovery.signal").touch()
    start(MAIN)
