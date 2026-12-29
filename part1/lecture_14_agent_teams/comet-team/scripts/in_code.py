"""Who gets the message? This time, our own code decides, and not the front desk."""

import asyncio
import time
import warnings

warnings.filterwarnings("ignore")
from google.adk.agents import BaseAgent
from google.adk.events import Event
from google.adk.labs.classifiers import Choice, LlmClassifier
from google.genai import types

from agents.comet.team import SMALL, billing, contracts, login, technical
from scripts.helper import Talk
from scripts.messages import MESSAGES

QUESTION = Choice(instructions="Which department should answer this customer?",
                  criteria={agent.name: agent.description for agent in (billing, technical, contracts, login)}
                  | {"person": "Everything else, or the customer is angry, or wants to talk to a person."})


class Router(BaseAgent):
    """An agent without a model of its own. It sorts, and it hands over."""

    async def _run_async_impl(self, ctx):
        text = ctx.user_content.parts[0].text
        answer = (await LlmClassifier(model=SMALL).classify(input=text, questions={"department": QUESTION})).answers["department"]
        sure = answer.probabilities[answer.choice]
        ctx.session.state["last"] = f"{answer.choice} {sure:.2f}"
        if answer.choice == "person" or sure < 0.6:
            yield Event(author=self.name, content=types.ModelContent("One moment, a colleague will help you."))
            return
        async for event in self.find_agent(answer.choice).run_async(ctx):
            yield event


def router() -> Router:
    return Router(name="router", sub_agents=[agent.clone() for agent in (billing, technical, contracts, login)])


async def main():
    right, start = 0, time.perf_counter()
    for text, wanted in MESSAGES:
        answer = (await LlmClassifier(model=SMALL).classify(input=text, questions={"department": QUESTION})).answers["department"]
        right += answer.choice == wanted
        if answer.choice != wanted or answer.probabilities[answer.choice] < 0.8:
            print(f"{text[:60]:<62} {answer.choice:<10} {answer.probabilities[answer.choice]:.2f}  wanted: {wanted}")
    print(f"{right} of {len(MESSAGES)} right, {(time.perf_counter() - start) / len(MESSAGES):.1f} seconds each\n")
    for text in ("My bill is wrong, I paid twice!", "You are all idiots, I want to talk to your boss!", "Which wine goes with fish?"):
        result = await Talk(router()).say(text)
        print(f"{text}\n   {result.path}\n   {result.who}: {result.text[:90]}")


if __name__ == "__main__":
    asyncio.run(main())
