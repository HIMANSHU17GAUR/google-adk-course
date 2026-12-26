"""The event loop: the agent works, reports, waits, and works again."""

import asyncio

from google.adk.agents import BaseAgent
from google.adk.events import Event, EventActions
from google.adk.runners import InMemoryRunner
from google.genai import types


class ThreeSteps(BaseAgent):
    async def _run_async_impl(self, ctx):
        for step in ("box is packed", "label is printed", "truck is loaded"):
            print(f"  agent : I work ... {step}")
            yield Event(
                author=self.name,
                invocation_id=ctx.invocation_id,
                content=types.Content(parts=[types.Part(text=step)]),
                actions=EventActions(state_delta={"step": step}),
            )
            print(f"  agent : I go on. In the state I read: {ctx.session.state['step']}")


async def main():
    runner = InMemoryRunner(agent=ThreeSteps(name="three_steps"))
    runner.auto_create_session = True
    message = types.Content(role="user", parts=[types.Part(text="go")])
    async for event in runner.run_async(
        user_id="anna", session_id="s1", new_message=message
    ):
        print(f"program: I got the event: {event.content.parts[0].text}")
        await asyncio.sleep(1)


asyncio.run(main())
