"""A new connection for each request, or a pool?"""

import asyncio

from db import ADDRESS, connect, middle_ms
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from slow_road import slow_road

SEARCH = "SELECT * FROM guests WHERE email = %s"
ASHA = ["asha@example.com"]
REQUESTS = 50


def open_pool(address, size):
    return ConnectionPool(
        address,
        min_size=size,
        max_size=size,
        kwargs={"autocommit": True, "row_factory": dict_row},
        open=True,
    )


def new_each_time(address):
    """Open the door, ask, close the door."""
    with connect(address) as db:
        db.execute(SEARCH, ASHA).fetchone()


def from_the_pool(pool):
    """Borrow an open door, ask, give it back."""
    with pool.connection() as db:
        db.execute(SEARCH, ASHA).fetchone()


def measure(address):
    """The middle of 50 requests, one after another."""
    slow = middle_ms(lambda: new_each_time(address), REQUESTS)
    with open_pool(address, 5) as pool:
        pool.wait()  # all five doors are open
        fast = middle_ms(lambda: from_the_pool(pool), REQUESTS)
    print(f"  a new connection each time {slow:8.1f} ms")
    print(f"  from a pool of 5           {fast:8.1f} ms")


async def main():
    print("on this laptop, no distance")
    measure(ADDRESS)
    async with slow_road() as far_address:
        print("with a pretend network in the middle")
        await asyncio.to_thread(measure, far_address)


if __name__ == "__main__":
    asyncio.run(main())
