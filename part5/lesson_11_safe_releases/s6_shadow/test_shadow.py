"""The copy must not change anything. No server, no model."""

import os
import sqlite3
import tempfile

import pytest

os.environ["STAYDESK_DB"] = tempfile.mkdtemp() + "/hotel.db"

import robot  # noqa: E402, F401  first: the wall to Gemini
import sys  # noqa: E402

sys.path.append("../s5_split")
import only_look  # noqa: E402
import release_3  # noqa: E402
from shadow import numbers  # noqa: E402

HOTEL = os.environ["STAYDESK_DB"]


def test_the_copy_can_read_but_not_write():
    db = only_look.only_reading(HOTEL)
    assert db.execute("SELECT COUNT(*) FROM hotels").fetchone()[0]
    with pytest.raises(
        sqlite3.OperationalError, match="readonly"
    ):
        db.execute("DELETE FROM stock")


def test_the_numbers_count_and_not_the_words():
    a, b = {"text": "It costs Rs 8,400."}, {"text": "Rs 8,400!"}
    assert numbers(a) == numbers(b)


def test_the_error_waits_for_the_end_of_the_month():
    assert (
        release_3.problem_with("2027-01-08", "2027-01-10") is None
    )
    assert release_3.problem_with("2027-01-30", "2027-02-01")
