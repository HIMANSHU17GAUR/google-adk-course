"""A customer writes to the lamp shop: uv run python -m scripts.ask "Where is my lamp? Order 1001." """

import asyncio
import sys
import warnings

from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.genai import types

from agents.lamp_shop.agent import root_agent

warnings.filterwarnings("ignore")


async def talk(agent, *questions: str, runner=None, show_answers=False):
    runner = runner or InMemoryRunner(app=App(name="shop", root_agent=agent))
    await runner.session_service.create_session(app_name="shop", user_id="ida", session_id="chat")
    for question in questions:
        print(f"\ncustomer   {question}")
        async for event in runner.run_async(user_id="ida", session_id="chat", new_message=types.UserContent(question)):
            for part in event.content.parts if event.content else []:
                if part.function_call:
                    print(f"{event.author:<10} -> {part.function_call.name}({', '.join(f'{k}={v!r}' for k, v in part.function_call.args.items())})")
                elif part.function_response and show_answers:
                    print(f"           <- {str(part.function_response.response)[:230]}")
                elif part.text and not event.partial and not part.thought:
                    print(f"{event.author:<10} {part.text.strip()}")
            if event.error_code:
                print(f"{event.author:<10} ERROR {event.error_code}: {event.error_message}")


if __name__ == "__main__":
    asyncio.run(talk(root_agent, *(sys.argv[1:] or ["Hello! Where is my lamp? My order is 1001."])))
