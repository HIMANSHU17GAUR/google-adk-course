"""Our private PostgreSQL on this laptop (see s0_postgres)."""

import psycopg

HOST = "staydesk@127.0.0.1:55606"


def url(name, driver=""):
    return f"postgresql{driver}://{HOST}/{name}"


def fresh(name):
    """Makes an empty database. An old one goes away first."""
    with psycopg.connect(url("postgres"), autocommit=True) as db:
        db.execute(f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")
        db.execute(f"CREATE DATABASE {name}")
    return url(name)
