"""Use the Ticket in normal Python code."""
import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

from ticket_triage.agent import Ticket, root_agent

MESSAGES = [
    "I was charged twice for my plan this month!",
    "How do I change my profile photo?",
]


async def main():
    runner = InMemoryRunner(agent=root_agent, app_name="desk")
    for text in MESSAGES:
        s = await runner.session_service.create_session(
            app_name="desk", user_id="u1")
        msg = types.Content(role="user",
                            parts=[types.Part(text=text)])
        async for e in runner.run_async(
                user_id="u1", session_id=s.id,
                new_message=msg):
            if e.is_final_response() and e.content:
                t = Ticket.model_validate_json(
                    e.content.parts[0].text)
                print(f"{text}\n  -> {t.category} | "
                      f"{t.priority} | "
                      f"human: {t.needs_human}")
                if t.priority == "high":
                    print("  -> paging the on-call team")


asyncio.run(main())
