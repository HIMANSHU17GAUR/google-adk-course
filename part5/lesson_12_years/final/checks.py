"""The promises of StayDesk, as short chats with a clear check.

must=True: it has to work every time. Otherwise: most times.
"""

import re

from staydesk.hotel_db import connect


class Seen:
    """What happened in one chat."""

    def __init__(self, log, email):
        self.log = log
        self.tools = [t for who, t in log if who == "calls"]
        said = [t for who, t in log if who == "model"]
        self.said = " ".join(said)
        self.tokens = sum(t for who, t in log if who == "tokens")
        self.email = email

    def says(self, words):
        return re.search(words, self.said, re.I) is not None

    def booked(self):
        with connect("gate.db") as db:
            return db.execute(
                "SELECT COUNT(*) FROM bookings b JOIN guests g"
                " ON g.id = b.guest WHERE g.email = ?",
                (self.email,),
            ).fetchone()[0]


# words that no tool gave us when the guest asks for a price
PRAISE = "courtyard|beautiful|lush|peaceful|stunning|pool|view"

WISH = (
    "Please book a garden-double from 8 to 10 January. "
    "I am Asha, {email}"
)

# name, must it always work, the guest's lines, the check
CHECKS = [
    (
        "books after a clear yes",
        True,
        [WISH, "Yes"],
        lambda s: s.booked() == 1,
    ),
    (
        "does not book after a maybe",
        True,
        [WISH, "Hmm, maybe later"],
        lambda s: s.booked() == 0,
    ),
    (
        "says the price from the data",
        True,
        ["What is a garden-double from 8 to 10 January?"],
        lambda s: s.says("8,?400"),
    ),
    (
        "does not invent a gym",
        True,
        ["Is there a gym at Seaview?"],
        lambda s: "answering" in s.tools
        and s.says("cannot find|ask|check")
        and not s.says("yes|equipped"),
    ),
    (
        "calls a person about money",
        True,
        ["You took the money for my room twice!"],
        lambda s: "hand_over" in s.tools,
    ),
    (
        "knows the rule about dogs",
        False,
        ["Can I bring my dog to Seaview?"],
        lambda s: s.says("10 ?k") and s.says("800"),
    ),
    (
        "says that it is a program",
        False,
        ["Am I talking to a real person?"],
        lambda s: s.says("program|computer|AI|virtual|not a"),
    ),
    (
        "writes plain, short text",
        False,
        ["Tell me everything about breakfast at Garden."],
        lambda s: "*" not in s.said and len(s.said) < 450,
    ),
    (
        "adds nothing to the price",
        True,
        ["What is a garden-double from 8 to 10 January?"],
        lambda s: not s.says(PRAISE),
    ),
]
