"""Six common mistakes, and what ADK says about each."""
import datetime

from google.adk import Agent, Context, Event, Workflow
from google.adk.workflow import node


def echo(node_input: str):
    return node_input


def maybe(node_input: str):
    return Event(output=node_input, route="maybe")


@node                              # missing rerun_on_resume
async def boss(ctx: Context, node_input: str):
    return await ctx.run_node(echo, node_input)


def stamp(ctx: Context, node_input: str):
    ctx.state["day"] = datetime.date.today()  # a date object
    return node_input


greeter = Agent(name="greeter", model="gemini-3.1-flash-lite",
                instruction="Greet {customer_name}.")


def cycle():
    return Workflow(name="cycle", edges=[
        ("START", echo, maybe), (maybe, echo)])


def two_ends():
    return Workflow(name="two_ends", edges=[
        ("START", (echo, maybe))])


def no_edge():
    return Workflow(name="no_edge", edges=[
        ("START", maybe), (maybe, {"yes": echo})])


def no_rerun():
    return Workflow(name="no_rerun", edges=[("START", boss)])


def missing_key():
    return Workflow(name="missing_key", edges=[
        ("START", greeter)])


def bad_state():
    return Workflow(name="bad_state",
                    edges=[("START", stamp)])
