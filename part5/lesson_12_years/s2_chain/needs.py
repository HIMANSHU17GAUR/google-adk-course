"""Not every wish needs every part. So each wish has its own
number. We count from the SLA pages, as in staydesk.py.

python needs.py
"""

from chain import MINUTES, chain

RUN, SQL, GEMINI = 0.9995, 0.9995, 0.995
FULL = RUN, SQL, GEMINI
WISHES = {  # what each wish needed before, and what it needs now
    "a price, a booking": (FULL, FULL),
    "breakfast, from the hotel book": (FULL, (RUN, SQL)),
    "a way to a person": (FULL, (RUN,)),
    "help in a fire": ((RUN, SQL), (RUN,)),
}


def minutes(parts):
    return MINUTES * (1 - chain(*parts))


if __name__ == "__main__":
    print(f"{'calculated: minutes down in a month':<38}before   now")
    for wish, (before, now) in WISHES.items():
        row = f"{minutes(before):>6.0f}{minutes(now):>6.0f}"
        print(f"{wish:<38}{row}")
