"""A workflow in Python with a question in the middle. Which lines run twice?"""

import asyncio

from google.adk import Context, Event, Workflow
from google.adk.events import RequestInput
from google.adk.workflow import node

from scripts.helper import Desk

EMAILS = []


def write_email(node_input):
    EMAILS.append("a step has sent this")
    return "sent"


def ask(node_input):
    yield RequestInput(message="Grace, is that okay?", response_schema=bool)


@node(rerun_on_resume=True)
async def plan(ctx: Context, node_input):
    EMAILS.append("the plan itself has sent this")
    await ctx.run_node(write_email, "go")
    yes = await ctx.run_node(ask)
    return Event(message=f"Grace says {'yes' if yes else 'no'}.")


async def main():
    desk = Desk(Workflow(name="again", edges=[("START", plan)]))
    question = (await desk.send("go")).question
    print("Before the answer:", *EMAILS, sep="\n   ")
    print((await desk.reply(question, True)).text)
    print("After the answer:", *EMAILS, sep="\n   ")


asyncio.run(main())
