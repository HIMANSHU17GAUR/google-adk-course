"""All prices come from one file: prices.toml."""

import tomllib
from pathlib import Path

FILE = Path(__file__).with_name("prices.toml")
PRICES = tomllib.loads(FILE.read_text())


def cents(model, read, wrote, cached=0, tier="standard"):
    """The price of one model call, in US cents.

    read: all input tokens. The cached ones are a part of them.
    wrote: all output tokens, the answer and the thinking.
    """
    fresh_price, cached_price, out_price = PRICES[model][tier]
    dollars = (
        (read - cached) * fresh_price
        + cached * cached_price
        + wrote * out_price
    ) / 1_000_000
    return dollars * 100
