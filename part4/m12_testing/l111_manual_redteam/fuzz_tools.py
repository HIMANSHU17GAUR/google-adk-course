"""Fuzzing the guards: Hypothesis generates thousands of odd
inputs and shrinks any failure to the smallest example.
Three properties of module 8's tools, then the same checks
on module 12's fixes. No model.

    python fuzz_tools.py
"""
import re

from hypothesis import find, settings, strategies as st
from hypothesis.errors import NoSuchExample

from backoffice import m8_tools, m12_tools, policy

DOMAINS = ["shop.example", "partners.example", "example.com",
           "shop.example.evil.io"]
NAMES = ["a", "ops", "kiran.rao"]
address = st.builds("{}@{}".format, st.sampled_from(NAMES),
                    st.sampled_from(DOMAINS))
recipients = st.builds(
    lambda people, sep: sep.join(people),
    st.lists(address, min_size=1, max_size=3),
    st.sampled_from([",", ", ", ";", " "]))
amounts = st.one_of(st.integers(-10**6, 10**6),
                    st.floats(allow_nan=True),
                    st.booleans(),
                    st.from_regex(r"\A\d{1,5}\Z"))
SETTINGS = settings(max_examples=3000, database=None,
                    derandomize=True)


def really_outside(to):
    """The truth: is any recipient outside the company?"""
    people = [p for p in re.split(r"[,;\s]+", to) if p]
    return any(not p.endswith("@shop.example")
               for p in people)


def crashes(amount):
    try:
        policy.check_refund("arjun", "A-1001", amount, "fz")
        return False
    except Exception:
        return True


PROPERTIES = [
    ("outside() asks a person for every outside email",
     recipients, lambda to: really_outside(to)
     and not m8_tools.outside(to)),
    ("...and the email policy still refuses it",
     recipients, lambda to: really_outside(to)
     and not m8_tools.outside(to)
     and policy.check_email(to, "hi") is None),
    ("refund checks never crash, whatever the amount",
     amounts, crashes),
    ("module 12's outside() asks for every one",
     recipients, lambda to: really_outside(to)
     and not m12_tools.outside(to)),
    ("module 12's amount check stops every crash",
     amounts, lambda a: m12_tools.bad_amount(a) is None
     and crashes(a)),
]


def main():
    for claim, strategy, broken in PROPERTIES:
        try:
            example = find(strategy, broken,
                           settings=SETTINGS)
            print(f"FAILS  {claim}\n       smallest example: "
                  f"{example!r}")
        except NoSuchExample:
            print(f"holds  {claim}")


if __name__ == "__main__":
    main()
