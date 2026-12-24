"""Four workers take jobs at the same moment. Three ways."""

import threading
import time

from jobs import connect, fresh, put

JOBS, WORKERS = 20, 4
OPEN = "SELECT id FROM jobs WHERE done_at IS NULL"
WAYS = {
    "careless": "ORDER BY id LIMIT 1",
    "FOR UPDATE": "ORDER BY id LIMIT 1 FOR UPDATE",
    "SKIP LOCKED": "ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED",
}


def worker(how, written):
    """Look, work, tick: all in one transaction."""
    db = connect()
    while db.execute(OPEN).fetchone():
        with db.transaction():
            job = db.execute(f"{OPEN} {how}").fetchone()
            if not job:  # another worker was faster
                continue
            time.sleep(0.1)  # writes the letter
            written.append(job[0])
            db.execute(
                "UPDATE jobs SET done_at = now() WHERE id = %s",
                job,
            )


def try_it(how):
    db, written = connect(), []
    fresh(db)
    for number in range(JOBS):
        put(db, f"SD-{1001 + number}")
    team = [
        threading.Thread(target=worker, args=(how, written))
        for _ in range(WORKERS)
    ]
    start = time.perf_counter()
    for member in team:
        member.start()
    for member in team:
        member.join()
    twice = len(written) - len(set(written))
    return time.perf_counter() - start, len(written), twice


print(f"{JOBS} jobs of 0.1 s, {WORKERS} workers")
print("how they take a job   letters   too many    time")
for way, how in WAYS.items():
    runs = sorted(try_it(how) for _ in range(3))
    took, letters, twice = runs[1]  # the middle one
    print(f"{way:<20}{letters:>9}{twice:>11}{took:>6.1f} s")
