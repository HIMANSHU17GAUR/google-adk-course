"""Ten guests, and everybody needs the slow partner."""

import asyncio

import partner
from google.adk.agents.run_config import (
    RunConfig,
    ToolThreadPoolConfig,
)
from ten_guests import guest, slow_desk

partner.SECONDS = 1


def normal_def(room: str) -> dict:
    """Asks the partner. A normal function: it blocks."""
    return partner.old_library(room)


def threads(number):
    pool = ToolThreadPoolConfig(max_workers=number)
    return RunConfig(tool_thread_pool_config=pool)


TESTS = [
    ("async, but blocks", partner.blocks, None),
    ("normal def", normal_def, None),
    ("normal def, ADK pool of 4", normal_def, threads(4)),
    ("normal def, ADK pool of 10", normal_def, threads(10)),
    ("async, with await", partner.waits, None),
]


async def main():
    await guest(slow_desk(partner.waits))  # warm up
    print("stand-in model; 10 guests, the partner needs 1 second")
    print("the tool                      fastest   slowest guest")
    for name, tool, config in TESTS:
        times = await asyncio.gather(
            *(guest(slow_desk(tool), config) for _ in range(10))
        )
        print(f"{name:<28}{min(times):>8.1f} s", end="")
        print(f"{max(times):>8.1f} s")


asyncio.run(main())
