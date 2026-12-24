"""A small StayDesk. The robot has the times of a real run.

Real run with Gemini, seconds until (first_word.py, one run):
  dog question:    sign 1.5   first word 7.6   end 7.8
  price question:  sign 1.3   first word 2.5   end 2.7
The last call of the price question needs 1.2 and 0.2 seconds.
We take the same for the dog question. Then 4.9 seconds are left
for the search and the reader. How these 4.9 split into 0.4 and
4.5 is our guess, not a measurement.
"""

import asyncio
from pathlib import Path

from google.adk import Agent, Workflow
from google.adk.apps import App
from robot import Robot

HERE = Path(__file__).parent
ASKED = "Can I bring my dog to Seaview?"
SAID = "Yes, dogs up to 10 kg are welcome. It is Rs 800 a night."


async def look_up(node_input: str):
    """Finds the section. The waiting is the embedding call."""
    await asyncio.sleep(0.4)
    text = (HERE / "documents" / "seaview.md").read_text()
    return next(s for s in text.split("\n## ") if "Pets" in s)


reader = Agent(
    name="reader", model=Robot(turns=[(4.5, 0, "10 kg, Rs 800")])
)
answering = Workflow(
    name="answering",
    description="Answers questions about the hotel.",
    input_schema=str,
    edges=[("START", look_up, reader)],
)
front_desk = Agent(
    name="front_desk",
    model=Robot(
        turns=[
            (1.5, 0, [("answering", {"request": ASKED})]),
            (1.2, 0.2, SAID),
        ]
    ),
    tools=[answering],
)


def app(*plugins):
    return App(
        name="staydesk", root_agent=front_desk, plugins=plugins
    )
