"""Long-term memory: remember a customer across sessions."""
import asyncio

from google.adk.agents import Agent
from google.adk.memory import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import preload_memory
from google.genai import types

agent = Agent(
    name="cafe_buddy",
    model="gemini-2.5-flash",
    instruction=(
        "You are a cafe assistant. If you remember the "
        "customer from earlier visits, use it. "
        "Answer in two sentences."
    ),
    tools=[preload_memory],   # looks up memory every turn
)

sessions = InMemorySessionService()
memory = InMemoryMemoryService()
runner = Runner(agent=agent, app_name="cafe",
                session_service=sessions,
                memory_service=memory)


async def chat(sid: str, text: str):
    print(f"User:  {text}")
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    async for e in runner.run_async(
            user_id="asha", session_id=sid, new_message=msg):
        if e.is_final_response() and e.content:
            print(f"Agent: {e.content.parts[0].text.strip()}")


async def main():
    print("--- Monday: session 1 ---")
    s1 = await sessions.create_session(app_name="cafe",
                                       user_id="asha")
    await chat(s1.id, "Hi! I love masala chai and I am "
                      "allergic to nuts. One chai, please.")
    done = await sessions.get_session(
        app_name="cafe", user_id="asha", session_id=s1.id)
    await memory.add_session_to_memory(done)  # save to memory

    print("\n--- Friday: a brand new session 2 ---")
    s2 = await sessions.create_session(app_name="cafe",
                                       user_id="asha")
    await chat(s2.id, "Suggest a drink and a snack for me.")


asyncio.run(main())
