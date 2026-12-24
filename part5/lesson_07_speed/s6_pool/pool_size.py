"""20 guests at once. How many connections do they need?"""

import time
from concurrent.futures import ThreadPoolExecutor

from db import ADDRESS
from pool import open_pool
from psycopg_pool import PoolTimeout

GUESTS = 20


def one_guest(pool, patience=30):
    """A query of 50 ms. How long until the guest has it?"""
    start = time.perf_counter()
    try:
        with pool.connection(timeout=patience) as db:
            db.execute("SELECT pg_sleep(0.05)")
    except PoolTimeout:
        return None  # no door became free
    return (time.perf_counter() - start) * 1000


def together(size, patience=30):
    with open_pool(ADDRESS, size) as pool:
        pool.wait()
        with ThreadPoolExecutor(GUESTS) as guests:
            jobs = [
                guests.submit(one_guest, pool, patience)
                for _ in range(GUESTS)
            ]
            return [job.result() for job in jobs]


def main():
    print("20 guests at once, each query needs 50 ms")
    print("connections   fastest    middle   slowest")
    for size in (1, 2, 5, 10, 20):
        t = sorted(together(size))
        print(f"{size:<11}{t[0]:>7.0f} ms{t[9]:>7.0f} ms", end="")
        print(f"{t[-1]:>7.0f} ms")
    times = together(1, patience=0.3)
    print("1 connection, and nobody waits longer than 300 ms:")
    print(f"  {times.count(None)} of 20 guests got an error")


if __name__ == "__main__":
    main()
