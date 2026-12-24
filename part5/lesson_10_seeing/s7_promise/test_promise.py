"""The arithmetic of the promise, and all the alerts."""

from collections import Counter
from datetime import timedelta

import pytest
from alerts import RULES, alarms, count
from budget import budget
from evening import evening
from how_long import minutes
from many_evenings import WHAT, delays
from simple import failures, rings
from week import LEAK, QUIET, SECRET, look

EVENING = range(18 * 60, 24 * 60)


def test_the_budget():
    part, time = budget(99.5, 30)
    assert part == pytest.approx(0.005)  # 1 answer of 200
    assert time == timedelta(hours=3, minutes=36)


def test_everything_breaks_at_20():
    """The calculated time and the simulated time are the same."""
    asked = Counter({m: 10 for m in range(24 * 60)})
    bad = Counter({m: 10 for m in range(20 * 60, 24 * 60)})
    first = alarms(asked, bad, "fast")[0][0]
    assert first - 20 * 60 + 1 == 5  # after 5 full minutes
    assert minutes("fast", 1.0) == "4 min"  # 4.3, to be exact


def test_no_guests_no_alarm():
    assert alarms(Counter(), Counter(), "naive") == []


def test_count():
    line = {"time": "2027-01-05T21:10:03+05:30", "outcome": "ok"}
    tool = {**line, "message": "tool x", "outcome": "error"}
    asked, bad = count([tool, {**line, "message": "answer"}])
    assert asked[21 * 60 + 10] == bad[21 * 60 + 10] == 1


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_three_kinds_of_evenings(seed):
    names = list(RULES)
    rings = {
        kind: dict(zip(names, look(seed, secret)[0]))
        for kind, secret in (
            ("quiet", QUIET),
            ("fire", SECRET),
            ("leak", LEAK),
        )
    }
    assert rings["quiet"]["naive"] > 0  # false alarms
    assert rings["quiet"]["fast"] == rings["quiet"]["slow"] == 0
    assert rings["fire"]["fast"] > 0
    assert rings["leak"]["fast"] == 0  # too small for it
    assert rings["leak"]["slow"] > 0


def test_one_tool_alone_is_faster_on_all_20_evenings():
    every, garden = (delays(way, "fast") for way in WHAT.values())
    assert garden[-1] < every[0]  # its worst beats the best


def who_rings(seed, secret):
    pairs = failures(evening(seed, secret)).items()
    return [pair for pair, failed in pairs if rings(failed)]


@pytest.mark.parametrize("seed", range(5))
def test_the_simple_alert_rings_only_for_the_broken_pair(seed):
    bad = ("garden", "check_rooms")
    assert who_rings(seed, QUIET) == []
    assert who_rings(seed, SECRET) == [bad]
    assert who_rings(seed, LEAK) == [bad]
