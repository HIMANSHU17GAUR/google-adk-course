"""Finds card numbers in a text. Normal code: no model, and always the same result."""

import re

LOOKS_LIKE_A_CARD = re.compile(r"\d(?:[ -]?\d){12,18}")


def is_a_card(number: str) -> bool:
    """The last digit of each card is a check digit. So a phone number is not a card."""
    digits = [int(sign) for sign in number if sign.isdigit()][::-1]
    return (
        sum(digits[::2]) + sum(sum(divmod(2 * digit, 10)) for digit in digits[1::2])
    ) % 10 == 0


def hide_cards(text: str) -> str:
    return LOOKS_LIKE_A_CARD.sub(
        lambda found: "[card number]" if is_a_card(found[0]) else found[0], text
    )
