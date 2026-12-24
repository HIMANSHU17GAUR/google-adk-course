"""Three simple rules. No model is needed, and no person."""

import re

PRICE = re.compile(r"Rs ([\d,]+\d)")
HINDI = re.compile(r"[\u0900-\u097f]")  # the Devanagari letters


def price_is_known(chat):
    """Each price in the answer must come from a tool."""
    prices = PRICE.findall(chat["answer"])
    known = {f"{value:,}" for value in chat["tool"].values()}
    return all(price in known for price in prices)


def not_empty(chat):
    return bool(chat["answer"].strip())


def same_language(chat):
    """A question in Hindi letters needs an answer in them."""
    texts = chat["question"], chat["answer"]
    if not texts[1].strip():
        return True  # this is the problem of another rule
    asked, answered = (bool(HINDI.search(text)) for text in texts)
    return asked == answered


RULES = {
    "price is known": price_is_known,
    "not empty": not_empty,
    "same language": same_language,
}


def problems(chat):
    """The names of all rules that this chat breaks."""
    return [name for name, ok in RULES.items() if not ok(chat)]
