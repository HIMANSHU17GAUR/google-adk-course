"""Can somebody turn the code of a guest back into the address?

A thief has our log file. He makes a list of many possible
addresses, and he makes the code of each one himself.
"""

import hashlib
import time
from itertools import product

from as_json import nickname

FIRST = """asha ravi lena omar mina arun priya kavya rahul
anita sunil meena vikram neha rohan divya amit pooja""".split()
LAST = """rao shah iyer khan das nair patel gupta mehta singh
joshi kapoor menon reddy bose sharma verma chopra""".split()
HOSTS = ["example.com", "example.org", "example.net"]


def plain(guest):
    """A hash without a secret: everybody can make it."""
    return hashlib.sha256(guest.encode()).hexdigest()[:12]


def guesses():
    """asha@..., asha.rao@..., asharao7@... and so on."""
    for first, host in product(FIRST, HOSTS):
        yield f"{first}@{host}"
        for last, end in product(LAST, ["", *range(10)]):
            yield f"{first}.{last}{end}@{host}"


def steal(code):
    """Tries the whole list. Returns the address, or None."""
    for tried, guest in enumerate(guesses(), 1):
        if plain(guest) == code:
            return guest, tried
    return None, tried


if __name__ == "__main__":
    asha = "asha.verma7@example.org"
    print("a thief has a code from our log, and guesses:")
    for name, code in (
        ("hash without a secret", plain(asha)),
        ("hash with our secret", nickname(asha)[2:]),
    ):
        start = time.perf_counter()
        guest, tried = steal(code)
        ms = (time.perf_counter() - start) * 1000
        print(f"  {name:<23}{code}  {guest or 'not found'}")
        print(f"  {'':<23}{tried:,} guesses in {ms:.1f} ms")
