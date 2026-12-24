"""How many model calls for one question? A stand-in model, no cost."""
import asyncio
import logging

from google.adk import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types

ASK = "Is a double room free at Seaview on 8 January?"
calls = []
logging.disable(logging.CRITICAL)      # only our own lines


def check_rooms(room_type: str, arrive: str, leave: str) -> dict:
    """Free rooms and the price for a stay."""
    return {"free": 2, "total_rs": 6500}


class StandIn(BaseLlm):
    """Plays the model: calls the next tool, then writes a sentence."""
    model: str = "stand-in"
    plan: list = []                      # tools to call, in this order

    async def generate_content_async(self, llm_request, stream=False):
        last = llm_request.contents[-1].parts[-1]
        size = len(str(llm_request.config.system_instruction or ""))
        calls.append((self.model, size))
        tools = list(llm_request.tools_dict)
        done = last.function_response is not None
        step = next((p for p in self.plan if p[0] in tools), None)
        if done or step is None:
            part = types.Part(text="Yes, two rooms are free.")
        else:
            part = types.Part.from_function_call(name=step[0], args=step[1])
        yield LlmResponse(content=types.Content(role="model", parts=[part]))


STAY = {"room_type": "seaview-double",
        "arrive": "2027-01-08", "leave": "2027-01-09"}
ROOMS = [("check_rooms", STAY)]


def rooms_agent(**more):
    return Agent(name="rooms", model=StandIn(model="rooms", plan=ROOMS),
                 description="Knows free rooms and prices.",
                 instruction="Use check_rooms.", tools=[check_rooms], **more)


def one_agent():
    return Agent(name="front_desk", model=StandIn(model="desk", plan=ROOMS),
                 instruction="Use check_rooms.", tools=[check_rooms])


def hands_over():
    go = [("transfer_to_agent", {"agent_name": "rooms"})]
    return Agent(name="manager", model=StandIn(model="manager", plan=go),
                 instruction="Send the guest to the right agent.",
                 sub_agents=[rooms_agent()])


def asks_a_helper():
    ask = [("rooms", {"request": ASK})]
    return Agent(name="manager", model=StandIn(model="manager", plan=ask),
                 instruction="Ask the right helper, then answer.",
                 sub_agents=[rooms_agent(mode="single_turn")])


async def count(agent):
    calls.clear()
    runner = InMemoryRunner(agent=agent, app_name="count")
    session = await runner.session_service.create_session(
        app_name="count", user_id="asha")
    message = types.Content(role="user", parts=[types.Part(text=ASK)])
    async for _ in runner.run_async(user_id="asha", session_id=session.id,
                                    new_message=message):
        pass


if __name__ == "__main__":
    print("one question:", ASK)
    for name, make in [("one agent", one_agent),
                       ("a manager hands over", hands_over),
                       ("a manager asks a helper", asks_a_helper)]:
        asyncio.run(count(make()))
        print(f"{name:25}{len(calls)} model calls   first text:"
              f" {calls[0][1]} characters")
        print(" " * 25 + " > ".join(who for who, _ in calls))
