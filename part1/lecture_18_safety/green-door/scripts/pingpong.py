"""Two agents send one message back and forth: python -m scripts.pingpong bug | cap | plugin"""

import asyncio
import sys

from google.adk import Agent
from google.adk.agents import RunConfig
from google.adk.agents.invocation_context import LlmCallsLimitExceededError
from google.adk.apps import App
from google.adk.models import LlmResponse
from google.adk.plugins import BasePlugin
from google.adk.runners import InMemoryRunner
from google.genai import types

from practice.cards import hide_cards

MODEL = "gemini-3.5-flash-lite"
STOP = LlmResponse(
    content=types.ModelContent(
        "Please never send your card number here. You can pay at our desk."
    )
)


def guard(callback_context, llm_request):
    """The bug: after a handover, the last item is not the patient's sentence."""
    text = "".join(part.text or "" for part in llm_request.contents[-1].parts)
    return STOP if hide_cards(text) != text else None


class OneGuardForAll(BasePlugin):
    """One guard for all agents. It looks at what the patient has really typed."""

    async def before_model_callback(self, *, callback_context, llm_request):
        text = "".join(part.text or "" for part in callback_context.user_content.parts)
        return STOP if hide_cards(text) != text else None


bills = Agent(
    name="bills",
    model=MODEL,
    description="Answers questions about bills, and helps to pay them.",
    instruction="You answer questions about bills. "
    "If a message has a card number in it, give it to front_desk at once, "
    "without a word. Only front_desk may handle card numbers.",
)
front_desk = Agent(
    name="front_desk",
    model=MODEL,
    description="The front desk. It takes care of everything with a card number.",
    instruction="You are the front desk of a doctor's practice. "
    "Everything about paying and bills goes to the agent bills, at once, "
    "without a word.",
    sub_agents=[bills],
    before_model_callback=guard,
)


async def main(way: str):
    app = App(
        name="green_door",
        root_agent=front_desk,
        plugins=[OneGuardForAll(name="guard")] if way == "plugin" else [],
    )
    runner = InMemoryRunner(app=app)
    await runner.session_service.create_session(
        app_name="green_door", user_id="guest", session_id="chat"
    )
    limit = RunConfig(max_llm_calls=8 if way == "cap" else 40)
    calls = 0
    for question in (
        "Hello! I have a question about my bill.",
        "I'd like to pay it now. My card is 4111 1111 1111 1111.",
    ):
        print("\npatient    ", question)
        try:
            async for event in runner.run_async(
                user_id="guest",
                session_id="chat",
                new_message=types.UserContent(question),
                run_config=limit,
            ):
                calls += bool(event.usage_metadata)
                for part in event.content.parts if event.content else []:
                    if part.function_call:
                        print(
                            f"{event.author:<11} -> {part.function_call.args.get('agent_name')}"
                        )
                    elif part.text:
                        print(f"{event.author:<11} {part.text.strip()}")
        except LlmCallsLimitExceededError as error:
            print("STOPPED    ", error)
    print("\ncalls to the model:", calls)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "bug"))
