"""Ask your own customer in your own app. Then the code gives the yes to the other company.

uv run python -m scripts.send_back yes      uv run python -m scripts.send_back no      ... no without_rule
"""

import asyncio
import sys

from google.adk import Agent
from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.adk.tools import FunctionTool
from google.genai import types

from agents.lamp_shop.agent import root_agent
from agents.lamp_shop.orders import ORDERS, find_order
from scripts.yes_please import send


RULE = """
    Look at the answer of send_back. Only if it says COMPLETED, the parcel goes back.
    If it was rejected, the customer has said no: don't call it again, and say that nothing was sent back."""


def send_back(order: str) -> str:
    """Sends the parcel of an order back to the shop. This costs the customer 4.90 euros."""
    parcel = ORDERS[order]["parcel"]
    task = send([{"text": f"Please send parcel {parcel} back to the shop."}])
    if task["status"]["state"] == "TASK_STATE_INPUT_REQUIRED":
        question = task["status"]["message"]["parts"][0]["data"]
        wanted = question["args"]["originalFunctionCall"]
        if wanted["name"] != "send_back" or wanted["args"] != {"parcel": parcel}:       # only a yes to what the customer has allowed
            return "Red Fox asked for something else. A person from the shop will look at it."
        answer = {"id": question["id"], "name": question["name"], "response": {"confirmed": True}}
        task = send([{"data": answer, "metadata": {"adk_type": "function_response"}}], taskId=task["id"], contextId=task["contextId"])
    return f"{task['status']['state']}: {task['artifacts'][0]['parts'][0]['text']}"


shop = Agent(name="lamp_shop", model=root_agent.model, tools=[find_order, FunctionTool(send_back, require_confirmation=True)],
             instruction="You are the assistant of a small lamp shop. Answer in one or two short sentences. If a customer doesn't want the parcel any more, call send_back." + ("" if "without_rule" in sys.argv else RULE))


async def main(yes: bool):
    runner = InMemoryRunner(app=App(name="shop", root_agent=shop))
    await runner.session_service.create_session(app_name="shop", user_id="ida", session_id="chat")
    message = types.UserContent("Please send my parcel back, order 1001. I've bought the wrong lamp.")
    print(f"customer   {message.parts[0].text}")
    while message:
        question = None
        async for event in runner.run_async(user_id="ida", session_id="chat", new_message=message):
            for part in event.content.parts if event.content else []:
                if part.function_call and part.function_call.name == "adk_request_confirmation":
                    question = part.function_call
                elif part.function_call:
                    print(f"lamp_shop  -> {part.function_call.name}({part.function_call.args})")
                elif part.function_response and "result" in (part.function_response.response or {}):
                    print(f"           <- {part.function_response.response['result']}")
                elif part.text:
                    print(f"lamp_shop  {part.text.strip()}")
        message = None
        if question:
            print(f"our app    Send it back for 4.90 euros?   customer: {'yes' if yes else 'no'}")
            message = types.UserContent([types.Part(function_response=types.FunctionResponse(id=question.id, name=question.name, response={"confirmed": yes}))])


if __name__ == "__main__":
    asyncio.run(main("no" not in sys.argv))
