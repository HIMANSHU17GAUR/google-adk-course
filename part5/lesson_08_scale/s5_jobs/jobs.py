"""A work queue in PostgreSQL. Five small steps."""

import os
from pathlib import Path

import psycopg

DB = os.getenv(
    "DB",
    "host=127.0.0.1 port=55808 dbname=staydesk user=staydesk",
)
HERE = Path(__file__).parent


def connect():
    """Every statement is its own short transaction."""
    return psycopg.connect(DB, autocommit=True)


def fresh(db):
    db.execute("SET client_min_messages = warning")
    db.execute((HERE / "jobs.sql").read_text())


def put(db, booking):
    db.execute(
        "INSERT INTO jobs (booking) VALUES (%s)", [booking]
    )


def take(db):
    """The next free job. It is ours for 3 seconds."""
    return db.execute(
        "UPDATE jobs SET tries = tries + 1,"
        " free_at = now() + interval '3 seconds'"
        " WHERE id = (SELECT id FROM jobs"
        "   WHERE done_at IS NULL AND free_at <= now()"
        "   ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED)"
        " RETURNING id, booking, tries"
    ).fetchone()


def done(db, job, worker):
    """Letter and tick together. False: the letter was there."""
    number, booking, _ = job
    with db.transaction():
        new = db.execute(
            "INSERT INTO letters VALUES (%s, %s)"
            " ON CONFLICT (booking) DO NOTHING",
            [booking, worker],
        ).rowcount
        db.execute(
            "UPDATE jobs SET done_at = now() WHERE id = %s",
            [number],
        )
    return new == 1


def failed(db, job, error):
    """Try again later: after 1 second, then after 2."""
    db.execute(
        "UPDATE jobs SET error = %s,"
        " free_at = now() + tries * interval '1 second'"
        " WHERE id = %s",
        [str(error), job[0]],
    )


def bury(db):
    """Three tries, and still not done? Out of the line."""
    return db.execute(
        "WITH tired AS (DELETE FROM jobs WHERE done_at IS NULL"
        "   AND tries >= 3 AND free_at <= now() RETURNING *)"
        " INSERT INTO dead_jobs"
        " SELECT id, booking, tries, error FROM tired"
        " RETURNING id, booking"
    ).fetchall()
