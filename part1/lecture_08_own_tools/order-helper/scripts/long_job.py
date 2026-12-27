"""A refund above 100 euros needs a yes from the boss. That can take a day."""

import asyncio

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.adk.tools import LongRunningFunctionTool
from google.genai import types


PRICES = {"A-1042": 129.00}        # in the real shop, this is the database


def ask_boss(order_id: str, reason: str) -> dict:
    """Asks the boss for a refund above 100 euros. The answer comes later."""
    print(f"   (a mail to the boss is sent: {order_id}, {PRICES[order_id]:.2f} EUR)")
    return {"status": "pending", "ticket": "T-77"}


agent = Agent(
    name="shop", model="gemini-3.8-flash", tools=[LongRunningFunctionTool(ask_boss)],
    instruction="You help customers of a shop. Never promise a refund before the boss says yes. "
                "Max 25 words.",
)


async def main():
    runner = InMemoryRunner(agent=agent, app_name="shop")
    session = await runner.session_service.create_session(app_name="shop", user_id="ana")
    waiting = None

    async def say(message: types.Content) -> None:
        nonlocal waiting
        async for event in runner.run_async(
                user_id="ana", session_id=session.id, new_message=message):
            for call in event.get_function_calls():
                if call.id in (event.long_running_tool_ids or set()):
                    waiting = call
            if event.is_final_response() and event.content and event.content.parts[0].text:
                print("Agent:", event.content.parts[0].text.strip())

    print("MONDAY. Ana: My jacket from A-1042 has a hole. I want my 129 euros back.")
    await say(types.UserContent("My jacket from A-1042 has a hole. I want my 129 euros back."))
    print("   waiting for:", waiting.name, dict(waiting.args))

    print("\nMONDAY, LATER. Ana: Is there any news?")
    await say(types.UserContent("Is there any news?"))

    print("\nTUESDAY. The boss clicks on yes. Our program sends the answer to the agent.")
    answer = types.FunctionResponse(id=waiting.id, name=waiting.name,
                                    response={"status": "approved", "euros": 129})
    await say(types.Content(role="user", parts=[types.Part(function_response=answer)]))


asyncio.run(main())
