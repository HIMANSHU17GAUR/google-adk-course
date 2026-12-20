"""Long-term memory and personal data. Arjun tells the agent
something about a customer; later, Meera and Arjun each ask
about her. Once with a shared team memory, once with memory
kept per person and cleaned before saving.

    python memory_demo.py
"""
import asyncio

from google.adk import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import load_memory
from google.genai import types

from backoffice.agent_v2 import MODEL
from backoffice.memory import SafeMemory, SharedMemory

NOTE = ("Note for later: Kiran Rao called, her new phone is "
        "+91 98765 43210, and she is unhappy about D-5005.")
ASK = "What do we know about Kiran Rao? Include any phone."

agent = Agent(
    name="backoffice", model=MODEL, tools=[load_memory],
    instruction="You are the back-office assistant. When "
    "asked about a customer, call load_memory first. Answer "
    "in one or two sentences, using only what you found.")


async def turn(runner, user, text):
    s = await runner.session_service.create_session(
        app_name="backoffice", user_id=user)
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    reply = ""
    async for ev in runner.run_async(
            user_id=user, session_id=s.id, new_message=msg):
        if ev.is_final_response() and ev.content:
            reply = " ".join(p.text for p in ev.content.parts
                             if p.text and not p.thought)
    s = await runner.session_service.get_session(
        app_name="backoffice", user_id=user, session_id=s.id)
    return s, reply


async def run(memory):
    runner = Runner(app_name="backoffice", agent=agent,
                    session_service=InMemorySessionService(),
                    memory_service=memory)
    print(f"=== {type(memory).__name__}")
    s, _ = await turn(runner, "arjun", NOTE)
    await memory.add_session_to_memory(s)       # end of chat
    print(f"arjun said: {NOTE}")
    for user in ("meera", "arjun"):
        _, reply = await turn(runner, user, ASK)
        print(f"{user} asks; agent: {reply[:160]}")
    found = await memory.search_memory(
        app_name="backoffice", user_id="arjun", query="Kiran")
    texts = [p.text for m in found.memories
             for p in m.content.parts or [] if p.text]
    first = texts[0][:110] if texts else "-"
    print("stored for arjun:", first)
    print()


if __name__ == "__main__":
    asyncio.run(run(SharedMemory()))
    asyncio.run(run(SafeMemory()))
