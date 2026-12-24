"""Two tables, written in the same moment. Two different times?

python clocks.py
Run tables.py first. We only read its database.
"""

import psycopg

from pg import url

with psycopg.connect(url("s3")) as db:
    zone = db.execute("SHOW timezone").fetchone()[0]
    print("time zone of this PostgreSQL:", zone)
    for table in (
        "events",
        "sessions",
        "app_states",
        "user_states",
    ):
        column = (
            "timestamp" if table == "events" else "update_time"
        )
        ask = f"SELECT max({column}) FROM {table}"
        time = db.execute(ask).fetchone()[0]
        print(f"{table:12} {time:%H:%M}")
