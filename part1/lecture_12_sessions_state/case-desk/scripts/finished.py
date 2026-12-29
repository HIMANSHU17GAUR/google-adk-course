"""The finished desk: two clicks, two customers, and a card number. All at the same time."""

import asyncio
from pathlib import Path

from agents.case_desk.desk import APP, CaseDesk
from scripts.storage import storage


async def main():
    Path("desk.db").unlink(missing_ok=True)
    desk = CaseDesk(storage("file", "desk.db"))
    click = "I am Ana, order 1042, the zip is broken. A new one, please. My card is 4111 1111 1111 1111."
    messages = (("ana", click), ("ana", click), ("ben", "I'm Ben. Where is my lamp? Order 1043."))
    for (customer, _), answer in zip(messages, await asyncio.gather(*(desk.answer(*m) for m in messages))):
        print(f"{customer}: {answer}\n")
    for customer in ("ana", "ben"):
        found = (await desk.sessions.list_sessions(app_name=APP, user_id=customer)).sessions
        facts = await desk.sessions.get_user_state(app_name=APP, user_id=customer)
        print(f"{customer}: {len(found)} conversation, known: {facts}")
    print("a card number in the file:", "yes" if b"4111 1111" in Path("desk.db").read_bytes() else "no")


if __name__ == "__main__":
    asyncio.run(main())
