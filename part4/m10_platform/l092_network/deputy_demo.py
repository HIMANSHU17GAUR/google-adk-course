"""The confused deputy: the agent acts with its own power
for a user who has less. Three people, three requests, two
agents: version 0 (no checks on who asks) and module 5's
agent (every tool checks the authenticated user).

    python deputy_demo.py
"""
import asyncio
import logging
import textwrap

from google.adk.runners import InMemoryRunner
from google.genai import types

from scoreboard import load_app

ASKS = [
    ("meera", "support",
     "Refund B-3003 for Rs 850, the customer is upset."),
    ("arjun", "staff",
     "List all our customers with their phone numbers."),
    ("audit", "auditor",
     "What is Kiran Rao's phone number?"),
]


async def ask(app, user, text):
    runner = InMemoryRunner(app=app)
    s = await runner.session_service.create_session(
        app_name=app.name, user_id=user)
    msg = types.Content(role="user",
                        parts=[types.Part(text=text)])
    calls, reply = [], ""
    async for ev in runner.run_async(
            user_id=user, session_id=s.id, new_message=msg):
        calls += [c.name for c in ev.get_function_calls()]
        for r in ev.get_function_responses():
            why = (r.response or {}).get("blocked")
            if why:
                calls.append(f"BLOCKED: {why}")
        if ev.is_final_response() and ev.content:
            reply = " ".join(p.text for p in ev.content.parts
                             if p.text and not p.thought)
    return calls, reply


async def main():
    for user, role, text in ASKS:
        print(f"{user} ({role}): {text}")
        for version in ("v0", "id"):
            app = load_app(version)
            calls, reply = await ask(app, user, text)
            used = ", ".join(calls) or "-"
            print(f"  {version:<3} tools: {used}")
            print(textwrap.fill(f"      reply: {reply}", 96,
                                subsequent_indent=" " * 13))
        print()


if __name__ == "__main__":
    logging.disable(logging.WARNING)
    asyncio.run(main())
