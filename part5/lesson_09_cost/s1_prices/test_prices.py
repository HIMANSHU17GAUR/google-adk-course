"""We check the price function with numbers from our head."""

from datetime import date
from pathlib import Path

import pytest
from prices import PRICES, cents

FLASH = "gemini-3.5-flash"
MILLION = 1_000_000


def test_one_million_tokens_cost_the_list_price():
    assert cents(FLASH, MILLION, 0) == pytest.approx(150)
    assert cents(FLASH, 0, MILLION) == pytest.approx(900)


def test_cached_tokens_are_a_part_of_the_input():
    assert cents(FLASH, MILLION, 0, MILLION) == pytest.approx(15)


def test_an_unknown_model_is_an_error_and_not_free():
    with pytest.raises(KeyError):
        cents("gemini-9-flash", 1, 1)


def test_every_price_has_a_date_and_a_page():
    for name, group in PRICES.items():
        assert isinstance(group["checked"], date), name
        assert group["url"].startswith("https://"), name


def test_every_folder_has_the_same_prices():
    here = Path(__file__).parent
    for name in ("prices.toml", "prices.py", "calls.toml"):
        original = (here / name).read_text()
        for copy in here.parent.glob(f"*/{name}"):
            assert copy.read_text() == original, copy
