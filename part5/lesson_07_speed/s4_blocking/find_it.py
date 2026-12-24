"""Python can tell us who blocks: the debug mode of asyncio."""

import asyncio
import logging
import re

import partner
from ten_guests import guest, slow_desk

partner.SECONDS = 1


class Short(logging.Handler):
    """Prints only the useful end of the very long warning."""

    def emit(self, record):
        took = re.search(r"took .* seconds", record.getMessage())
        if took:
            print("  asyncio warns: one step", took.group())


logging.getLogger("asyncio").addHandler(Short())
logging.getLogger("asyncio").propagate = False
asyncio.run(guest(slow_desk(partner.waits)))  # warm up

print("stand-in model; the partner needs 1 second")
for tool in (partner.blocks, partner.waits):
    print(tool.__name__)
    asyncio.run(guest(slow_desk(tool)), debug=True)
