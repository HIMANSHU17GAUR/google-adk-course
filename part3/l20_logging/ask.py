"""A busy morning: four customers ask the support app.

    python ask.py
"""
import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

from support.agent import app

QUESTIONS = [
    "Where is my TV? Order A-2002.",
    "My kettle from order A-1001 arrived broken. Refund it. "
    "Call me on 98765 43210.",
    "What is the status of order Z-9999?",
    "Refund Rs 6500 for my microwave, order D-5005. "
    "Write to kiran@example.com when it is done.",
]


async def ask(runner, question):
    session = await runner.session_service.create_session(
        app_name=app.name, user_id="customer")
    message = types.Content(role="user",
                            parts=[types.Part(text=question)])
    async for event in runner.run_async(
            user_id="customer", session_id=session.id,
            new_message=message):
        if event.is_final_response() and event.content:
            answer = event.content.parts[0].text.strip()
            print(f"Q: {question}\nA: {answer}\n")


async def main():
    runner = InMemoryRunner(app=app)
    for question in QUESTIONS:
        await ask(runner, question)


asyncio.run(main())
