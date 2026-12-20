"""A small, local personal-data detector: patterns with
checks, plus the names our store already knows. Fast and
free; it finds what it was written for, and nothing else.
Lesson 61 compares it with Sensitive Data Protection."""
import re

from . import store

PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
    "PHONE": r"\+91[ -]?\d{5}[ -]?\d{5}",
    "CARD": r"\b(?:\d[ -]?){12,15}\d\b",
    "PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b",
    "AADHAAR": r"\b\d{4} \d{4} \d{4}\b",
}
NAMES = [c["name"] for c in store.CUSTOMERS.values()]


def luhn(number):
    digits = [int(d) for d in re.sub(r"\D", "", number)][::-1]
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d > 4
                                      else d * 2)
                for i, d in enumerate(digits))
    return total % 10 == 0


def find(text):
    """[(kind, value)] in the order they appear. Where two
    findings overlap, the longer one wins."""
    hits = []
    for kind, pattern in PATTERNS.items():
        for m in re.finditer(pattern, text):
            if kind == "CARD" and not luhn(m[0]):
                continue
            hits.append((m.start(), m.end(), kind, m[0]))
    for name in NAMES:
        for m in re.finditer(re.escape(name), text):
            hits.append((m.start(), m.end(), "PERSON", name))
    kept, end = [], -1
    for a, b, kind, value in sorted(
            hits, key=lambda h: (h[0], h[0] - h[1])):
        if a >= end:
            kept.append((kind, value))
            end = b
    return kept
