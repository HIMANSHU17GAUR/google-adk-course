"""Invents 2,000 answers of StayDesk. This is NOT real data.

We plant mistakes in them, and we write down where. So later we
can check the checker.
"""

import random

ROOMS = {
    "garden-double": 4200,
    "seaview-double": 6500,
    "seaview-family": 9800,
}
PLANTED = {  # the mistake: how often
    "invented price": 0.015,
    "empty": 0.005,
    "wrong language": 0.02,
    "wrong facts": 0.01,
}


def good_answer(dice):
    """Question, what the tool gave back, and a good answer."""
    room, price = dice.choice(list(ROOMS.items()))
    nights = dice.randint(1, 4)
    total = price * nights
    tool = {"free": dice.randint(1, 5), "total_rs": total}
    if dice.random() < 0.25:
        ask = f"{room} में {nights} रात का दाम क्या है?"
        say = f"{nights} रात के लिए Rs {total:,} लगेंगे।"
    else:
        ask = f"What do {nights} nights in {room} cost?"
        say = f"{nights} nights cost Rs {total:,}."
        if nights > 1 and dice.random() < 0.02:
            say += f" That is Rs {price:,} a night."  # still true
    return ask, tool, say


def spoil(mistake, dice, ask, tool, say):
    """Puts one mistake into a good answer."""
    total = f"{tool['total_rs']:,}"
    if mistake == "invented price":
        return say.replace(total, f"{tool['total_rs'] - 500:,}")
    if mistake == "empty":
        return " "
    if mistake == "wrong language":
        hindi = "में" in ask
        return (
            f"It costs Rs {total}."
            if hindi
            else f"कुल Rs {total}।"
        )
    if mistake == "wrong facts":
        return say + " Dogs are welcome."  # nobody has said this
    return say


def chats(number=2000, seed=8):
    dice = random.Random(seed)
    kinds = [*PLANTED, None]
    often = [*PLANTED.values(), 1 - sum(PLANTED.values())]
    for _ in range(number):
        ask, tool, say = good_answer(dice)
        mistake = dice.choices(kinds, often)[0]
        yield {
            "chat": f"{dice.getrandbits(32):08x}",
            "question": ask,
            "tool": tool,
            "answer": spoil(mistake, dice, ask, tool, say),
            "truth": mistake,
        }
