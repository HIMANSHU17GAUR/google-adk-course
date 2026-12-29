"""A writer and a critic, in a loop. When is it good enough? Three critics."""

import asyncio
import sys

from google.adk.agents import Agent, BaseAgent, LoopAgent
from google.adk.events import Event, EventActions
from google.adk.tools import exit_loop
from google.genai import types

from agents.comet.team import SMALL
from scripts.helper import Talk, nice

CRITICS = {
    "clear": "The rule: at most 12 words, with the street and the time. Is the rule met? Then call exit_loop. "
             "If not, say in one short sentence what is wrong.",
    "perfect": "You are very strict. Find the one thing that could still be better, and say it in one short sentence. "
               "Only if the message is perfect, call exit_loop.",
}


class Counter(BaseAgent):
    """A critic without a model. It can really count."""

    async def _run_async_impl(self, ctx):
        words = len(ctx.session.state["draft"].split())
        says = f"{words} words. " + ("Good." if words <= 12 else "At most 12 are allowed, make it shorter.")
        yield Event(author=self.name, content=types.ModelContent(says),
                    actions=EventActions(escalate=words <= 12, state_delta={"critic": says}))


def loop(kind: str) -> LoopAgent:
    writer = Agent(name="writer", model=SMALL, output_key="draft", include_contents="none",
                   instruction="Write a short message for the customers of Comet: a cable is broken in Rua do Sol, it is repaired "
                               "today until 6 pm. Only the message.\nThe last draft: {draft?}\nWhat the critic says: {critic?}")
    critic = Counter(name="critic") if kind == "code" else Agent(
        name="critic", model=SMALL, output_key="critic", include_contents="none", tools=[exit_loop],
        instruction=CRITICS[kind] + "\n\nThe message: {draft}")
    return LoopAgent(name="until_good", sub_agents=[writer, critic], max_iterations=4)


async def main():
    results = await asyncio.gather(*(Talk(loop(sys.argv[1])).say("Please write the message.") for _ in range(8)))
    for event in results[0].events:
        for part in event.content.parts if event.content else []:
            if part.text:
                print(nice(f"{event.author}: {part.text}"))
            elif part.function_call:
                print(f"{event.author}: calls {part.function_call.name}")
    drafts = [[e.content.parts[0].text for e in result.events if e.author == "writer"] for result in results]
    print("\neight runs")
    print("   drafts:               ", [len(texts) for texts in drafts])
    print("   words in the last one:", [len(texts[-1].split()) for texts in drafts])


if __name__ == "__main__":
    asyncio.run(main())
