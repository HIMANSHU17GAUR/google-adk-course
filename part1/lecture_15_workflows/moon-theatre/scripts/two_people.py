"""More than 5,000 euros: two people must say yes. Two questions are open at the same time."""

import asyncio

from google.adk import Event, Workflow
from google.adk.events import RequestInput
from google.adk.workflow import JoinNode, node

from scripts.helper import Desk


def person(name: str):
    def ask(node_input):
        yield RequestInput(message=f"{name}, may we pay 8,200 euros for the new stage?", response_schema=bool)
    return node(ask, name=name.lower())


def count(node_input: dict):
    return Event(message="Paid." if all(node_input.values()) else f"Not paid. The answers: {node_input}")


four_eyes = Workflow(name="four_eyes", edges=[("START", (person("Grace"), person("Omar")), JoinNode(name="both"), count)])


async def main():
    for omar in (True, False):
        desk = Desk(four_eyes)
        first = await desk.send("go")
        print("\nOpen:", *[q.args["message"] for q in first.questions], sep="\n   ")
        second = await desk.reply(first.questions[0], True)
        print("Grace says yes:", second.text or "we still wait for Omar")
        print(f"Omar says {'yes' if omar else 'no'}:", (await desk.reply(first.questions[1], omar)).text)


asyncio.run(main())
