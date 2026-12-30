"""Floor one: only our own code. No model, no internet, ready in a second."""

import pytest

from shop.tools import cancel_booking, find_booking, is_free, move_booking, price


class Desk:
    """A little stand-in for the tool context: it only has a state."""

    def __init__(self):
        self.state = {}


def test_from_three_days_on_it_is_ten_percent_less():
    assert price("e-bike", 2)["euros"] == 78
    assert price("e-bike", 4)["euros"] == 140


def test_the_days_can_also_come_as_text():
    assert price("e-bike", "4") == price("e-bike", 4)


@pytest.mark.parametrize("number, back", [("B-201", 36), ("B-202", 19.5)])
def test_money_back(number, back):
    assert cancel_booking(number, Desk())["euros_back"] == back


def test_nobody_gets_the_money_twice():
    desk = Desk()
    cancel_booking("B-201", desk)
    again = cancel_booking("B-201", desk)
    assert again["cancelled"] and "number" not in again  # only the old booking is shown


def test_a_full_day_stays_full():
    assert not is_free("e-bike", "2027-06-19")["free"]
    assert "error" in move_booking("B-202", "2027-06-19", Desk())
