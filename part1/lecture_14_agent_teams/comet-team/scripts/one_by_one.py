"""The writer writes, the editor makes it shorter. The state carries the text from one to the next."""

import asyncio
import warnings

from google.adk.agents import Agent, SequentialAgent

from agents.comet.team import SMALL
from scripts.helper import Talk, nice

warnings.filterwarnings("default", category=DeprecationWarning, message=".*SequentialAgent.*")

writer = Agent(name="writer", model=SMALL, output_key="draft",
               instruction="Write a message for the customers of Comet, an internet company: a cable is broken in Rua do Sol, "
                           "it is repaired today until 6 pm. Say sorry. Four sentences.")
editor = Agent(name="editor", model=SMALL, output_key="message", include_contents="none",
               instruction="Make this message shorter, for a phone. At most 20 words. Keep the street and the time.\n\n{draft}")

if __name__ == "__main__":
    talk = Talk(SequentialAgent(name="news", sub_agents=[writer, editor]))
    result = asyncio.run(talk.say("Please write the message."))
    for event in result.events:
        print("\n" + nice(f"{event.author}: {event.content.parts[0].text}"))
        print(f"      state: {list(event.actions.state_delta)}")
