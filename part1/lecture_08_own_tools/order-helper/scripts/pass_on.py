"""Two tools work together. The big thing stays in the state, and not in the conversation."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools import ToolContext

from scripts.helper import ask


def collect_reviews(item: str, tool_context: ToolContext) -> dict:
    """Step 1: collects all reviews of an item. Call this before count_stars."""
    reviews = [{"stars": 1 + (n * 7) % 5, "text": f"Review number {n} of the {item}"} for n in range(400)]
    tool_context.state["temp:reviews"] = reviews       # only for this one question
    return {"collected": len(reviews)}

def count_stars(tool_context: ToolContext) -> dict:
    """Step 2: calculates the average of the collected reviews."""
    reviews = tool_context.state.get("temp:reviews")
    if not reviews:
        return {"problem": "Nothing is collected yet.", "help": "Call collect_reviews first."}
    return {"average_stars": round(sum(r["stars"] for r in reviews) / len(reviews), 2)}


agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[collect_reviews, count_stars],
              instruction="You help the people in our shop. Max 15 words.")

result = asyncio.run(ask(agent, "How many stars does the rain jacket have?", show=True))
print(result.text.strip())
print("tokens in:", result.tokens_in, "  the 400 reviews were never sent to the model")
