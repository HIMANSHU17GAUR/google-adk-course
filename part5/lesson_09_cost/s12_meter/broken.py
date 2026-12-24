"""The table is away. Does the guest still get her answer?

python broken.py
"""

import asyncio
import logging
import sys

import desk
from meter import Meter

SAYS = "Is a family room free tonight?"
log = logging.getLogger("meter")


class CarefulMeter(Meter):
    """Counting money must never stop a guest."""

    async def after_model_callback(self, **what):
        try:
            await super().after_model_callback(**what)
        except Exception as error:
            log.warning("call not written down: %s", error)


async def ask(meter):
    meter.db.execute("DROP TABLE usage")  # now it is broken
    try:
        await desk.talk(meter, "lena", "seaview", SAYS)
        return "the guest gets her answer"
    except RuntimeError as error:
        return f"no answer, but an error:\n  {error}"


async def main():
    print("Stand-in model, and the table is away")
    print("Meter:", await ask(Meter()))
    print("CarefulMeter:", await ask(CarefulMeter()))


if __name__ == "__main__":
    show = logging.StreamHandler(sys.stdout)
    show.setFormatter(logging.Formatter("log: %(message)s"))
    log.addHandler(show)
    # ADK writes a long report of the error, too. Not here.
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    asyncio.run(main())
