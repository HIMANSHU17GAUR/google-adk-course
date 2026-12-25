"""Our own small PostgreSQL, only for this demo.

It listens only on this laptop, on port 56412. It has no
password (trust): never do this on a real server.
All its files are in the folder pgdata, next to this file.
"""

import os
import shutil
import subprocess
from pathlib import Path

BOX = Path(__file__).resolve().parent / "pgdata"
PORT = 56412
URL = f"postgresql://owner@127.0.0.1:{PORT}/postgres"
ONLY_HERE = f"-p {PORT} -h 127.0.0.1 -k ''"
os.environ["LC_ALL"] = "C"  # works on every laptop
os.environ["PATH"] += ":/opt/homebrew/bin"


def run(*command):
    words = [str(word) for word in command]
    subprocess.run(words, check=True, stdout=subprocess.DEVNULL)


def new_folder(folder, settings=""):
    """An empty database, with small pages for the diary (WAL)."""
    if (folder / "postmaster.pid").exists():  # an old run hangs
        old = "pg_ctl", "-D", str(folder), "-m", "immediate", "stop"
        subprocess.run(old, capture_output=True)
    shutil.rmtree(folder, ignore_errors=True)
    who = "-U", "owner", "-A", "trust", "-E", "UTF8"
    run("initdb", "-D", folder, *who, "--wal-segsize=1")
    with open(folder / "postgresql.conf", "a") as file:
        file.write(settings)


def start(folder):
    log = BOX / "server.log"
    run("pg_ctl", "-D", folder, "-l", log, "-o", ONLY_HERE, "-w",
        "start")


def crash(folder):
    """Like a power cut. And then the disk is gone, too."""
    run("pg_ctl", "-D", folder, "-m", "immediate", "stop")
    shutil.rmtree(folder)


def stop(folder):
    run("pg_ctl", "-D", folder, "-m", "fast", "-w", "stop")
