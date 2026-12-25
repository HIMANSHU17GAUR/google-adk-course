from pathlib import Path

from check import check
from timeline import budget, minute, numbers, read

FORM = Path("template.md").read_text()
PAGE = Path("postmortem.md").read_text()


def test_midnight_is_in_the_middle_of_the_night():
    assert minute("00:04") - minute("23:58") == 6


def test_the_numbers_of_the_night():
    found = numbers(read())
    assert found["guests had no answer"] == 59
    lost, may = budget(59)
    assert (lost, round(may)) == (118, 200)


def test_our_page_is_finished():
    assert all(fine for _, fine in check(PAGE, FORM))


def test_an_empty_form_is_not():
    assert not all(fine for _, fine in check(FORM, FORM))


def test_blame_is_found():
    page = PAGE + "It was the fault of the porter."
    assert dict(check(page, FORM))["no words of blame"] is False
