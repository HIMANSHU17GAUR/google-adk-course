"""Hides e-mail addresses and card numbers in a text."""

import re
from urllib.parse import unquote

MAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# 4-4-4-4 digits, or 4-6-5 for American Express. Between the
# groups: nothing, a space or a dash, but always the same.
CARD = re.compile(
    r"(?<![\w-])"
    r"(?:[2-6]\d{3}([ -]?)\d{4}\1\d{4}\1\d{4}"
    r"|3[47]\d\d([ -]?)\d{6}\2\d{5})"
    r"(?![\w-])"
)


def is_card(text):
    """The Luhn check: every real card number passes it.

    From the right, each second digit counts two times. The sum
    must end with 0.
    """
    digits = [int(sign) for sign in text if sign.isdigit()]
    total = 0
    for place, digit in enumerate(reversed(digits)):
        if place % 2:
            digit = digit * 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


def hide_card(match):
    return "[card]" if is_card(match[0]) else match[0]


def hide(text):
    if "%40" in text:  # an @ inside a web address
        text = unquote(text)
    text = MAIL.sub("[mail]", text)
    return CARD.sub(hide_card, text)
