"""A model that marks the answers of another model. It says yes or no, and why."""

import asyncio
from collections import Counter

from google import genai
from pydantic import BaseModel

MODEL = "gemini-3.8-flash"

FIRST = """You check the answers of a bike rental. Compare the answer with the good one.
Is it right? It may use other words.
It is wrong if a fact is different, if it promises something that isn't in the good answer,
or if it isn't in the language of the customer.

Customer:    {question}
Good answer: {good}
Answer:      {answer}"""

BETTER = """You check the answers of a bike rental. Compare the answer with the good one.
It is right if it says the same. Other words are fine. More details are fine, too, if they
are in the facts.
It is wrong if it isn't in the language of the customer, if something important is missing
or different, or if it says or promises something that isn't in the facts.

Facts:
{facts}

Customer:    {question}
Good answer: {good}
Answer:      {answer}"""


class Mark(BaseModel):
    why: str  # first the reason, then the mark
    right: bool


async def judge(
    question: str, good: str, answer: str, facts: str, text=BETTER, votes=1
) -> tuple[bool, str]:
    """Asks the judge once, or several times. Then the majority wins."""
    text = text.format(question=question, good=good, answer=answer, facts=facts)
    config = {"response_mime_type": "application/json", "response_schema": Mark}
    ask = genai.Client().aio.models.generate_content
    replies = await asyncio.gather(
        *[ask(model=MODEL, contents=text, config=config) for _ in range(votes)]
    )
    marks = [reply.parsed for reply in replies]
    right = Counter(mark.right for mark in marks).most_common(1)[0][0]
    return right, next(mark.why for mark in marks if mark.right == right)
