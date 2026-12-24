"""A backup is good only when a restore has worked. We test it.

python restore_test.py
"""

import subprocess
from pathlib import Path
from statistics import median
from time import perf_counter

from fill import check, fill
from pg import fresh, url

FILE = Path("staydesk.dump")


def run(*command):
    subprocess.run([str(word) for word in command], check=True)


def backup():
    """One file with everything: tables, rows, indexes."""
    run("pg_dump", "--format=custom", "-f", FILE, url("s10"))


def restore():
    """Into a new, empty database. Never over the old one."""
    new = fresh("s10_new")
    run("pg_restore", "--exit-on-error", "-d", new, FILE)


def seconds(job):
    """Three times, and we take the middle one."""
    times = []
    for _ in range(3):
        start = perf_counter()
        job()
        times.append(perf_counter() - start)
    return median(times)


if __name__ == "__main__":
    fill("s10")
    print(f"pg_dump      {seconds(backup):5.2f} s", end="   ")
    print(f"file: {FILE.stat().st_size / 1e6:.1f} MB")
    print(f"pg_restore   {seconds(restore):5.2f} s")
    old, new = check("s10"), check("s10_new")
    print("table                   rows  checksum      restored")
    for table, (rows, checksum) in old.items():
        same = (
            "the same"
            if new[table] == old[table]
            else "DIFFERENT"
        )
        print(f"{table:22}{rows:6}  {checksum}  {same}")
