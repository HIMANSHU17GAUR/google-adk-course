"""What does a call cost? The model counts the tokens, and we add them up."""

import asyncio
from collections import Counter

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say


def count(events) -> Counter:
    tokens = Counter()
    for event in events:
        usage = event.usage_metadata
        if not usage:
            continue
        for way, details in ("in", usage.prompt_tokens_details), ("out", usage.candidates_tokens_details):
            for detail in details or []:
                tokens[way, detail.modality.value.lower()] += detail.token_count
    return tokens


async def main():
    phone = Phone(root_agent, quiet=True)
    await phone.call(say("hello"), say("wake_up"), say("breakfast"), say("thanks"))
    number = 0
    for event in phone.events:
        if event.usage_metadata:
            number += 1
            usage = event.usage_metadata
            print(f"answer {number}: {usage.prompt_token_count:>6} tokens in, {usage.candidates_token_count or 0:>5} tokens out")
    print()
    for (way, kind), tokens in sorted(count(phone.events).items()):
        print(f"{way:<4}{kind:<7}{tokens:>7}")
    print(f"\nThe call: {phone.speaking_until:.0f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
