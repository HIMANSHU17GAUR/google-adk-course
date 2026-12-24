"""Which way keeps both bookings? PostgreSQL must run."""

import subprocess
import sys

import pytest

from isolation import LEVELS, happens
from stories import leaves_the_desk_empty


@pytest.mark.parametrize(
    "way, left",
    [
        ("careless", 4),
        ("lock", 3),
        ("one_step", 3),
        ("strict", 3),
    ],
)
def test_rooms_left_after_two_bookings(way, left):
    command = [sys.executable, "lost_update.py", way]
    lines = subprocess.check_output(command, text=True)
    assert f"{left} of 5 rooms" in lines


def test_only_serializable_keeps_somebody_at_the_desk():
    ends = [
        happens(leaves_the_desk_empty, level)
        for level in LEVELS.values()
    ]
    assert ends == ["happens", "happens", "stopped: error"]
