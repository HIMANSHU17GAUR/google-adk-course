"""One conversation, two models. Does the second one know what was said before?"""

import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.help_desk.agent import root_agent
import scripts.helper  # noqa: F401  (loads .env, hides warnings)

agent = root_agent.clone(update={"output_schema": None})
TURNS = [
    ("gemini-3.8-flash", "Hi, I'm Anna from Leeds. K-104 shows E07."),
    ("vertex_ai/openai/gpt-oss-120b-maas", "What was my name, and what should I do?"),
    ("gemini-4-neon", "Thanks! And which machine did we talk about?"),
]


async def main():
    runner = InMemoryRunner(agent=agent)
    session = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="anna")
    for model, question in TURNS:
        agent.model = model
        async for event in runner.run_async(
            user_id="anna", session_id=session.id, new_message=types.UserContent(question)
        ):
            if event.is_final_response() and event.content:
                answer = "".join(p.text or "" for p in event.content.parts if not p.thought)
                text = " ".join(answer.split())
                print(f"Anna: {question}\n{model.split('/')[-1]}: {text[:230]}\n")


asyncio.run(main())
