"""Eleven releases: the code before, and the code after."""

import contact
import nights
import versions as v

OLD = v.desk(v.flow())
OLD_2 = v.desk(v.confirmed(v.book_room))
NEW_NAME = v.desk(v.flow("reserve"))

CASES = {
    "nothing": (OLD, v.desk(v.flow())),
    "the tool has a new name": (OLD, NEW_NAME),
    "its waiting step has a new name": (
        OLD,
        v.desk(v.flow(ask=v.ask_for_yes)),
    ),
    "its form: email is now contact": (
        OLD,
        v.desk(v.flow(steps=contact)),
    ),
    "a step reads a new word": (
        OLD,
        v.desk(v.flow(steps=nights)),
    ),
    "a tool with confirmation, renamed": (
        OLD_2,
        v.desk(v.confirmed(v.make_booking)),
    ),
    "the way back from the new name": (NEW_NAME, OLD),
    "REPAIR: the old name still works": (
        OLD,
        v.desk(
            v.flow("reserve"), v.flow(), old_names=["booking"]
        ),
    ),
    "REPAIR: also with confirmation": (
        OLD_2,
        v.desk(
            v.confirmed(v.make_booking),
            v.confirmed(v.book_room),
            old_names=["book_room"],
        ),
    ),
    "REPAIR: the form knows both words": (
        OLD,
        v.desk(
            v.flow(
                steps=contact,
                form=contact.BothWish,
                book=contact.book_both,
            )
        ),
    ),
    "REPAIR: works without the new word": (
        OLD,
        v.desk(v.flow(steps=nights, book=nights.book_both)),
    ),
}
