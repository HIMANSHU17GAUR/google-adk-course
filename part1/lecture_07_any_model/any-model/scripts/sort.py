"""A classifier: no text, only a decision with a probability."""

import asyncio

from google.adk.labs.classifiers import Binary, Choice, LlmClassifier, Score

import scripts.helper  # noqa: F401  (loads .env, hides warnings)

classifier = LlmClassifier(model="gemini-3.5-flash-lite")
QUESTIONS = {
    "team": Choice(
        instructions="Which team should take this ticket?",
        criteria={
            "technician": "the machine is broken",
            "supplies": "beans, cups, milk",
            "billing": "invoices and payments",
        },
    ),
    "danger": Binary(instructions="Is there a danger for people?"),
    "mood": Score(
        instructions="How angry is the customer?",
        criteria=["calm", "a little annoyed", "angry", "wants to leave us"],
    ),
}
TICKETS = [
    "We need 20 bags of beans. Thank you, and happy new year!",
    "Third time this week! One more time, and we will find another company.",
    "It smells burnt near the machine, and also your invoice is wrong.",
]


async def one(ticket):
    return ticket, (await classifier.classify(input=ticket, questions=QUESTIONS)).answers


async def main():
    for ticket, answers in await asyncio.gather(*[one(t) for t in TICKETS]):
        team, danger, mood = answers["team"], answers["danger"], answers["mood"]
        print(ticket)
        print(f"   team    {team.choice:11}", {k: round(p, 2) for k, p in team.probabilities.items()})
        print(f"   danger  {danger.probability:.0%}")
        print(f"   mood    {mood.score:.1f} of 3")


asyncio.run(main())
