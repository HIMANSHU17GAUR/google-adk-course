"""Two places for a prepared answer. Who is the author?"""

import asyncio

from desk import front_desk
from google.adk.apps import App
from google.adk.plugins import BasePlugin
from google.adk.runners import InMemoryRunner
from prepared import prepared


class Prepared(BasePlugin):
    async def before_run_callback(self, *, invocation_context):
        return prepared(invocation_context)


async def ask(agent, *plugins):
    app = App(name="desk", root_agent=agent, plugins=plugins)
    runner = InMemoryRunner(app=app)
    events = await runner.run_debug("When is breakfast?", quiet=True)
    return events[-1].author


async def main():
    on_agent = front_desk.clone(
        update={"before_agent_callback": [prepared]}
    )
    print("the place               the author   the page shows it")
    for place, author in (
        ("before_run_callback", await ask(front_desk, Prepared("p"))),
        ("before_agent_callback", await ask(on_agent)),
    ):
        shown = "yes" if author == front_desk.name else "no"
        print(f"{place:<24}{author:<13}{shown}")


if __name__ == "__main__":
    asyncio.run(main())
