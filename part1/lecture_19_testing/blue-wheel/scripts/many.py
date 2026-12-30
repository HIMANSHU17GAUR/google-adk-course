"""The same question, many times: python -m scripts.many 10 "Can I get an e-bike on Saturday?" """

import asyncio
import sys

from scripts.ask import ask


async def main(times: int, question: str):
    for answer in await asyncio.gather(*[ask(question) for _ in range(times)]):
        print("-", " ".join(answer.text.split()))


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]), sys.argv[2]))
