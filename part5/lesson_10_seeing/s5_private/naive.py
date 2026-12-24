"""The first filter that everybody writes. It looks fine."""

import re


def hide(text):
    text = re.sub(r"[a-z.]+@[a-z.]+", "[mail]", text)
    return re.sub(r"\d{16}", "[card]", text)
