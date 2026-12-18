"""Rate many reviews at once: one worker per item."""
from collections import Counter
from typing import Literal

from google.adk import Agent, Event, Workflow
from pydantic import BaseModel


class Rating(BaseModel):
    stars: int            # 1 to 5
    topic: Literal["food", "delivery", "price", "service"]


def split(node_input: str) -> list[str]:
    """Reviews are separated by |"""
    return [r.strip() for r in node_input.split("|")
            if r.strip()]


rate = Agent(
    name="rate",
    model="gemini-3.1-flash-lite",
    instruction="Rate this restaurant review from 1 to 5 "
                "stars, and name its main topic.",
    output_schema=Rating,
    parallel_worker=True,       # one run per list item
    max_parallel_workers=3,     # at most 3 at a time
)


def summary(node_input: list[dict]):
    stars = [r["stars"] for r in node_input]
    avg = sum(stars) / len(stars)
    topics = Counter(r["topic"] for r in node_input)
    top = ", ".join(f"{t} {n}"
                    for t, n in topics.most_common())
    return Event(message=f"{len(stars)} reviews, average "
                         f"{avg:.1f} stars. Topics: {top}")


root_agent = Workflow(
    name="review_batch",
    edges=[("START", split, rate, summary)],
)
