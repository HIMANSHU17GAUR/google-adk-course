"""An index is not free: more space, and more work to write."""

from db import connect, middle_ms

NEW = """INSERT INTO bookings
  SELECT 900000 + n, 1 + (n * 7919) % 50000, 1 + n % 300,
         DATE '2027-02-01' + n % 300,
         DATE '2027-02-03' + n % 300, 1300000
  FROM generate_series(1, 50000) n"""


def number(db, question, *values):
    row = db.execute(f"SELECT {question} AS n", values).fetchone()
    return float(row["n"])


def write_and_remove(db):
    """Writes 50,000 bookings: ms, and MB in the diary."""
    before = db.execute("SELECT pg_current_wal_lsn() AS p")
    place = before.fetchone()["p"]
    took = middle_ms(lambda: db.execute(NEW), times=1)
    grown = number(
        db, "pg_wal_lsn_diff(pg_current_wal_lsn(), %s)", place
    )
    db.execute("DELETE FROM bookings WHERE id > 900000")
    db.execute("VACUUM bookings")
    return took, grown / 1_000_000


with connect() as db:
    db.execute("DROP INDEX IF EXISTS by_guest, by_arrive")
    size = number(db, "pg_relation_size('bookings')") / 1_000_000
    print(f"200,000 bookings: {size:.1f} MB")
    write_and_remove(db)  # warm up
    print("extra indexes   its size    50,000 new rows   written")
    for count, column in enumerate(("", "guest", "arrive")):
        mb = 0
        if column:
            name = f"by_{column}"
            db.execute(
                f"CREATE INDEX {name} ON bookings ({column})"
            )
            mb = number(db, f"pg_relation_size('{name}')")
        runs = sorted(write_and_remove(db) for _ in range(3))
        took, written = runs[1]
        print(f"{count:<14}{mb / 1e6:>9.1f} MB", end="")
        print(f"{took:>14,.0f} ms{written:>10.1f} MB")
