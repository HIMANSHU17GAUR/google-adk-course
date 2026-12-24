"""The guests of StayDesk in PostgreSQL, and the code over time.

Until now a guest had an email. Now some guests have only a
phone number. So the column email becomes the column contact.
"""

import psycopg

URL = "postgresql://staydesk@127.0.0.1:55111/postgres"
OLD_GUESTS = 20_000

CODE = {  # version of the code: how it writes, how it reads
    1: (
        "INSERT INTO guests (name, email) VALUES ('Asha', %s)",
        "SELECT name FROM guests WHERE email = %s",
    ),
    2: (  # writes both columns, reads both columns
        "INSERT INTO guests (name, email, contact)"
        " VALUES ('Asha', %s, %s)",
        "SELECT name FROM guests"
        " WHERE contact = %s OR email = %s",
    ),
    3: (
        "INSERT INTO guests (name, contact) VALUES ('Asha', %s)",
        "SELECT name FROM guests WHERE contact = %s",
    ),
}


def connect():
    return psycopg.connect(URL, autocommit=True)


def run(version, which, contact):
    """Fills in the contact as often as the command needs it."""
    command = CODE[version][which]
    return command, [contact] * command.count("%s")


def new_table():
    with connect() as db:
        db.execute("DROP TABLE IF EXISTS guests")
        db.execute(
            "CREATE TABLE guests (id SERIAL PRIMARY KEY,"
            " name TEXT NOT NULL, email TEXT NOT NULL UNIQUE)"
        )
        db.execute(
            "INSERT INTO guests (name, email)"
            " SELECT 'Guest', 'old' || n || '@example.com'"
            " FROM generate_series(1, %s) AS n",
            (OLD_GUESTS,),
        )
