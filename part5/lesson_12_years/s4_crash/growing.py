"""The hotel grows, and the way back gets longer.

python growing.py       invented bookings, 50,000 for each year
"""

import time
from statistics import median

import psycopg
from backups import MAIN, dump, from_dump
from box import BOX, URL, crash, new_folder, start, stop

FILL = """
CREATE TABLE bookings AS
SELECT id, md5(id::text) AS guest, md5('n' || id) AS note
FROM generate_series(1, %d) AS id;
ALTER TABLE bookings ADD PRIMARY KEY (id);
CREATE INDEX ON bookings (guest);"""


def way_back():
    """Seconds from the crash to a full, new database."""
    crash(MAIN)
    begin = time.time()
    from_dump()
    return time.time() - begin


print("our own PostgreSQL     backup file    crash to restored")
for year in 1, 5, 10:
    new_folder(MAIN)
    start(MAIN)
    with psycopg.connect(URL) as db:
        db.execute(FILL % (year * 50_000))
    dump()
    size = (BOX / "good.dump").stat().st_size / 1e6
    seconds = median(way_back() for _ in range(3))
    stop(MAIN)
    print(f"year {year:<2}{size:>23.0f} MB{seconds:>17.1f} s")
