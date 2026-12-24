"""Many guests at the same moment, each one in an own chat.

  python rush.py 1234 10
"""

import asyncio
import sys
import time

import agentplatform
import google.auth
from ask import words

QUESTION = "How much is seaview-double from 2027-01-08 to 2027-01-10?"
RIGHT = "13000"


async def guest(staydesk, number):
    """One guest: the seconds, and was the price right?"""
    start = time.perf_counter()
    try:
        answer = ""
        async for event in staydesk.async_stream_query(
            user_id=f"guest-{number}", message=QUESTION
        ):
            answer += " ".join(words(event))
        answer = answer.replace(",", "")
        result = "right" if RIGHT in answer else answer
    except Exception as error:
        result = type(error).__name__
    return time.perf_counter() - start, result


async def main(number, guests):
    _, project = google.auth.default()
    client = agentplatform.Client(
        project=project, location="us-central1"
    )
    staydesk = client.runtimes.get(
        name=f"projects/{project}/locations/us-central1/"
        f"reasoningEngines/{number}"
    )
    done = await asyncio.gather(
        *(guest(staydesk, n) for n in range(guests))
    )
    for seconds, result in sorted(done):
        print(f"{seconds:6.1f} s   {result}")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], int(sys.argv[2])))
