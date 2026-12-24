"""What can go wrong at each isolation level of PostgreSQL?

python isolation.py
Two connections, A and B, step by step.
"""

import psycopg
from psycopg import IsolationLevel as Level

import stories
from pg import fresh, url

LEVELS = {
    "READ COMMITTED": Level.READ_COMMITTED,
    "REPEATABLE READ": Level.REPEATABLE_READ,
    "SERIALIZABLE": Level.SERIALIZABLE,
}


def happens(problem, level):
    """Plays one story in a new database."""
    with psycopg.connect(fresh("s9iso")) as db:
        db.execute(stories.TABLES)
    with psycopg.connect(url("s9iso")) as a:
        with psycopg.connect(url("s9iso")) as b:
            a.isolation_level = b.isolation_level = level
            try:
                return "happens" if problem(a, b) else "never"
            except psycopg.errors.SerializationFailure:
                a.rollback()
                b.rollback()
                return "stopped: error"


if __name__ == "__main__":
    rows = {" ": LEVELS}
    for problem in (
        stories.sees_open_work,
        stories.sees_two_answers,
        stories.loses_an_update,
        stories.leaves_the_desk_empty,
    ):
        name = problem.__name__.replace("_", " ")
        rows[name] = [
            happens(problem, level) for level in LEVELS.values()
        ]
    for name, cells in rows.items():
        text = "".join(f"{cell:18}" for cell in cells)
        print(f"{name:24}{text}".rstrip())
