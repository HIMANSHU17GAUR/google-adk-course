"""The filter is good. But where do we put it?

One log line can have the address in three places: in the text,
in the values for the text, and in the error behind it.
"""

import io
import logging

from hide import hide

MAIL = "asha@example.com"


class OnlyText(logging.Filter):
    """Cleans the text, before the values are put into it."""

    def filter(self, record):
        record.msg = hide(record.msg)
        return True


class TextAndValues(logging.Filter):
    """Cleans the finished message."""

    def filter(self, record):
        record.msg, record.args = hide(record.getMessage()), ()
        return True


class WholeLine(logging.Formatter):
    """Cleans the last thing before the file: the whole line."""

    def format(self, record):
        return hide(super().format(record))


def write(setup):
    """Three log calls. Returns what the file would have."""
    file = io.StringIO()
    paper = logging.StreamHandler(file)
    if isinstance(setup, logging.Filter):
        paper.addFilter(setup)
    else:
        paper.setFormatter(setup)
    log = logging.Logger("staydesk")
    log.addHandler(paper)
    log.info(f"confirmation sent to {MAIL}")
    log.info("confirmation sent to %s", MAIL)
    try:
        raise ValueError(f"no such guest: {MAIL}")
    except ValueError:
        log.exception("booking failed")
    return file.getvalue()


def leaks(text):
    """In which of the three places is the address still there?"""
    message, value, *error = text.splitlines()
    return [MAIL in message, MAIL in value, MAIL in str(error)]


WAYS = {
    "no filter": logging.Formatter(),
    "clean record.msg": OnlyText(),
    "clean the message": TextAndValues(),
    "clean the whole line": WholeLine(),
}

if __name__ == "__main__":
    print("is the address in the file?")
    print(f"{'':<24}{'text':<8}{'value':<8}error")
    for name, setup in WAYS.items():
        cells = [
            "YES" if x else "no" for x in leaks(write(setup))
        ]
        print(f"{name:<24}{cells[0]:<8}{cells[1]:<8}{cells[2]}")
