"""Four ways to change the state from outside. One of them doesn't work."""

import asyncio

from google.adk.agents import Agent
from google.adk.events import Event, EventActions
from google.adk.sessions import InMemorySessionService

from scripts.helper import APP, Chat

agent = Agent(name="desk", model="gemini-3.5-flash-lite", output_key="last_answer",
              instruction="Answer with one word. Status of the parcel: {parcel?}")


async def main():
    sessions = InMemorySessionService()
    chat = Chat(agent, sessions)
    await chat.say("Hello!")

    async def look(title):
        print(f"{title:<34}", (await chat.session()).state.get("parcel", "nothing is there"))

    session = await chat.session()
    session.state["parcel"] = "in Porto"
    await look("1. session.state[...] =")

    await sessions.append_event(session, Event(author="parcel service", invocation_id="from-outside",
                                               actions=EventActions(state_delta={"parcel": "in Lisbon"})))
    await look("2. an event with a state_delta")

    result = await chat.say("Where is my parcel?", state={"parcel": "in Madrid"})
    await look("3. state_delta of the runner")
    print("   the agent says:", result.text)
    print("4. output_key:                    ", (await chat.session()).state["last_answer"])


if __name__ == "__main__":
    asyncio.run(main())
