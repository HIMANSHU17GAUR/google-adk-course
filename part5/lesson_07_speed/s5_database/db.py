"""Our door to the private PostgreSQL of this laptop."""

import statistics
import time
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

HERE = Path(__file__).parent
ADDRESS = (  # a toy password for a server that only we can reach
    "postgresql://staydesk:laptop-only@127.0.0.1:55107/postgres"
)


def connect(address=ADDRESS):
    return psycopg.connect(
        address, autocommit=True, row_factory=dict_row
    )


def fill():
    """Makes all tables again. Needs about two seconds."""
    with connect() as db:
        db.execute((HERE / "schema.sql").read_text())


def middle_ms(work, times=3):
    """Does the work three times: the middle time, in ms."""
    took = []
    for _ in range(times):
        start = time.perf_counter()
        work()
        took.append((time.perf_counter() - start) * 1000)
    return statistics.median(took)


if __name__ == "__main__":
    fill()
    with connect() as db:
        row = db.execute("SELECT count(*) AS n FROM bookings")
        print(f"{row.fetchone()['n']:,} bookings are ready")
