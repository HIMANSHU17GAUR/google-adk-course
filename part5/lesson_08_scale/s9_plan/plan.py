"""How many copies for the holiday sale? A small calculator.

python plan.py            our plan for the day
python plan.py 1200       one number: messages in a minute
"""

import math
import sys

# Measured on this laptop with the stand-in model (s1_load).
SLOW_ANSWER = 5  # seconds: 95 of 100 were faster, 100 guests
GUESTS_PER_COPY = 50  # we tested 100, and we plan with half
# Measured with the real model: a short chat of our gate.
TOKENS = 2_262  # most of these chats have one message
OUTPUT = 0.29  # thinking and answer (shop assistant, Part 3)
WEIGHT = 6  # Google counts one output token as six
# Our own decisions, and two limits from other people.
SPARE_COPIES = 1  # one copy may die
POOL = 10  # database connections for each copy
DATABASE = 97  # PostgreSQL: 100, and 3 are for the owner
MODEL = 2_000_000  # counted tokens a minute, Flash, tier 1

DAY = {
    "a normal evening": 60,
    "the day before": 300,
    "the sale opens": 2_400,
    "one hour later": 900,
    "the late evening": 200,
}


def plan(messages):
    """All numbers for so many messages in one minute."""
    guests = messages / 60 * SLOW_ANSWER  # Little's law
    copies = math.ceil(guests / GUESTS_PER_COPY) + SPARE_COPIES
    lines = copies * POOL
    tokens = messages * TOKENS * (1 - OUTPUT + OUTPUT * WEIGHT)
    problems = []
    if lines > DATABASE:
        problems.append("database")
    if tokens > MODEL:
        problems.append("model")
    return guests, copies, lines, tokens, problems


def show(name, messages):
    guests, copies, lines, tokens, problems = plan(messages)
    print(
        f"{name:<17}{messages:>9,}{guests:>9.0f}{copies:>8}"
        f"{lines:>10}{tokens / 1_000_000:>11.1f} M"
        f"   {', '.join(problems) or 'fine'}"
    )


def main():
    print("Example numbers. 5 s an answer: stand-in model")
    print(
        f"{'':<17}{'messages':>9}{'guests':>9}{'':>8}"
        f"{'database':>10}{'counted':>13}"
    )
    print(
        f"{'when':<17}{'a min.':>9}{'at once':>9}{'copies':>8}"
        f"{'lines':>10}{'tokens/min.':>13}   check"
    )
    if sys.argv[1:]:
        return show("your number", int(sys.argv[1]))
    for name, messages in DAY.items():
        show(name, messages)


if __name__ == "__main__":
    main()
