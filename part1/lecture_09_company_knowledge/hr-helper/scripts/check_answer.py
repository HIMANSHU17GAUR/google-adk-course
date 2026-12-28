"""A second look at each answer: is every sentence really in the handbook?"""

import asyncio
import re

from google.adk.integrations.discovery_engine import CheckGroundingClient, FactChunk

from library.search import search

QUESTION = "My kid has a fever. Can I stay at home?"
ANSWERS = [
    "Yes. You can stay at home for up to 8 days each year for each child under 12.",
    "Yes. You can stay at home for up to 10 days each year for each child under 12.",
    "Yes. You can stay at home for up to 8 days each year for each child under 12. "
    "Your partner can stay at home, too.",
]


def new_numbers(answer: str, texts: list[str]) -> set[str]:
    """Numbers in the answer that are in none of the sections. Costs nothing."""
    find = lambda text: set(re.findall(r"\d+(?:[.,]\d+)*", text))
    return find(answer) - find(" ".join(texts))


async def main():
    facts = [FactChunk(text=row["text"], title=row["source"]) for row in search(QUESTION)]
    client = CheckGroundingClient()
    for answer in ANSWERS:
        result = await client.check_grounding_async(answer_candidate=answer, facts=facts)
        print(f"\n{answer}\n   new numbers: {new_numbers(answer, [f.text for f in facts]) or 'none'}")
        print(f"   support: {result.support_score:.2f}")
        for support in result.metadata.grounding_supports or []:
            sources = [facts[i].title for i in support.grounding_chunk_indices]
            print(f"   proved: {support.segment.text!r} {sources}")


asyncio.run(main())
