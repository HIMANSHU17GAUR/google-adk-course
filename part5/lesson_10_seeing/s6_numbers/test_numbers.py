"""Are the numbers right, and is the secret well hidden?"""

import pytest
from by_hour import numbers, percentile, read
from evening import evening, save
from which import BAD, failures, late_pair


@pytest.mark.parametrize(
    "values, percent, wanted",
    [
        (range(1, 101), 95, 95),
        (range(1, 101), 50, 50),
        ([3, 1, 2], 50, 2),
        ([7], 95, 7),  # one guest at night
        ([1, 1, 1, 9], 95, 9),
    ],
)
def test_percentile(values, percent, wanted):
    assert percentile(values, percent) == wanted


def test_the_evening_is_always_the_same():
    lines = evening()
    assert lines == evening()
    assert len({line["chat"] for line in lines}) == 2000


def test_what_you_see_and_what_you_do_not_see():
    save()
    hours = {hour: numbers(x) for hour, x in read().items()}
    before, after = hours["20"], hours["22"]
    assert after["errors"] <= 5  # the page has no problem
    assert after["p50 s"] < before["p50 s"] * 1.2
    assert after["failed"] > before["failed"] * 10


def test_only_one_pair_is_bad():
    save()
    late = failures(late_pair)
    bad = [name for name, (n, x) in late.items() if x / n > 0.05]
    assert bad == [BAD]
