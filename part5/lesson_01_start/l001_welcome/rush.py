"""Failure 3: many guests at once. Prints waiting time and tokens."""
import asyncio
import statistics
import sys

from common import ask


async def one(i):
    try:
        return await ask(f"guest{i}", "Is there a room free at Garden tonight?")
    except Exception as e:                   # count failures, keep going
        return type(e).__name__, None, 0


async def main():
    for n in [int(x) for x in sys.argv[1:]] or [1, 10, 30]:
        r = await asyncio.gather(*(one(f"{n}_{i}") for i in range(n)))
        times = sorted(x[1] for x in r if x[1])
        tokens = [x[2] for x in r if x[1]]
        print(f"{n:3} guests at once: {len(times)} answered, "
              f"middle wait {statistics.median(times):.1f} s, "
              f"slowest {times[-1]:.1f} s, "
              f"over 10 s: {sum(t > 10 for t in times)}, "
              f"{statistics.mean(tokens):.0f} tokens each")

asyncio.run(main())
