"""What leaves the building? Every word that goes to Gemini, counted and searched.
python -m scripts.who_hears one    one chat for everything
python -m scripts.who_hears two    our code decides first: invoices stay in the house"""

import asyncio
import re
import sys

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner

from common.models import house
from common.shop import check_invoice, find_order, service_health

SECRET = ["R-78", "1290", "1200", "Bright Bulbs"]
sent = []


def listen(callback_context, llm_request):  # only on the agents that use Gemini
    sent.append(" ".join(str(p) for c in llm_request.contents for p in c.parts))


def cloud(name, tools=(), **more):
    model = "gemini-3.5-flash-lite"
    return Agent(name=name, model=model, tools=list(tools), before_model_callback=listen, **more)


SHORT = "Use your tool first. Answer in one short sentence."
invoices = Agent(
    name="invoices", model=house(), description="Checks invoices.", instruction=SHORT, tools=[check_invoice]
)
other = cloud("other", [service_health, find_order], description="Orders and services.", instruction=SHORT)
QUESTIONS = ["Is invoice R-78 correct?", "How is the payments service?"]


def last_words(events):  # a small model often thinks aloud. We leave the thoughts out
    return "".join(p.text or "" for p in events[-1].content.parts if not p.thought).strip()


async def ask(runner, text):
    if not (chat := await runner.session_service.get_session(app_name="x", user_id="grace", session_id="c")):
        chat = await runner.session_service.create_session(
            app_name="x", user_id="grace", session_id="c", state={"user:team": "finance"}
        )
    events = await runner.run_debug(text, user_id="grace", session_id="c", quiet=True)
    print("grace:", text, "\nagent:", last_words(events), "\n")


async def main():
    if sys.argv[1] == "one":
        door = cloud("door", instruction="Give each question to the right helper.", sub_agents=[invoices, other])
        runner = InMemoryRunner(agent=door, app_name="x")
        for q in QUESTIONS:
            await ask(runner, q)
    else:
        rooms = {
            "house": InMemoryRunner(agent=invoices, app_name="x"),
            "cloud": InMemoryRunner(agent=other, app_name="x"),
        }
        for q in QUESTIONS:
            private = re.search(r"\bR-\d+|invoice", q, re.I)  # plain code, and not a model
            await ask(rooms["house" if private else "cloud"], q)
    print("calls to Gemini:", len(sent))
    for word in SECRET:
        print(f"  {word:<13}", "has left the building" if any(word in s for s in sent) else "stayed in the house")


asyncio.run(main())
