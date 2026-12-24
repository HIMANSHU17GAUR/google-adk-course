"""The same words must give the same package. No network."""

import time

from twice import fresh_copy, pack


def test_only_a_fixed_date_gives_the_same_package():
    first = fresh_copy("one")
    time.sleep(3)
    second = fresh_copy("two")
    assert pack(first) != pack(second)
    date = (2027, 1, 5, 0, 0, 0)
    assert pack(first, date) == pack(second, date)
