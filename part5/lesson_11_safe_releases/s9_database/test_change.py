"""The three versions of the code must understand each other.

First: bash pg.sh start
"""

import psycopg
import pytest
from change import CONTRACT, EXPAND, FORGOTTEN, RENAME, move
from hotel import connect, new_table, run


@pytest.fixture
def db():
    new_table()
    with connect() as db:
        yield db


def meet(db, writer, reader):
    """One version writes a guest. Can the other one find him?"""
    contact = f"from{writer}@example.com"
    db.execute(*run(writer, 0, contact))
    return db.execute(*run(reader, 1, contact)).fetchone()


@pytest.mark.parametrize("a, b", [(1, 2), (2, 1), (2, 3), (3, 2)])
def test_neighbours_understand_each_other(db, a, b):
    db.execute(EXPAND)
    assert meet(db, a, b)


def test_version_1_and_3_do_not(db):
    db.execute(EXPAND)
    assert not meet(db, 1, 3)


def test_a_rename_breaks_the_old_code(db):
    db.execute(RENAME)
    with pytest.raises(psycopg.errors.UndefinedColumn):
        meet(db, 1, 1)


def test_nobody_is_lost(db):
    db.execute(EXPAND)
    move(db)
    db.execute(CONTRACT)
    old = db.execute(*run(3, 1, "old20000@example.com"))
    assert old.fetchone()


def test_code_3_does_not_find_a_forgotten_guest(db):
    db.execute(EXPAND)
    move(db)  # too early: code 1 still writes
    db.execute(*run(1, 0, "late@example.com"))
    assert not db.execute(
        *run(3, 1, "late@example.com")
    ).fetchone()
    assert db.execute(FORGOTTEN).fetchone() == (1,)
