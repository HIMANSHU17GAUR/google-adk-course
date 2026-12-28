"""Not yes or no, but one of three: the agent shows a list, and the person picks."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools import get_user_choice

from scripts.helper import Chat, names


def free_rooms(night: str) -> list[dict]:
    """Shows the free rooms for one night, for example 2027-01-15."""
    return [{"room": 3, "bed": "small, one bed", "euros": 80}, {"room": 7, "bed": "quiet, two beds", "euros": 110},
            {"room": 12, "bed": "big, with a balcony", "euros": 160}]


agent = Agent(name="front_desk", model="gemini-3.8-flash", tools=[free_rooms, get_user_choice],
              instruction="You help guests to find a room. Several rooms fit? Then call get_user_choice, with one "
                          "short line for each room. Never choose for the guest. One short sentence.")


async def main():
    chat = Chat(agent, user="lara")
    result = await chat.say("I need a room for the night of 15 January 2027.")
    print("calls:  ", names(result.calls))
    call = result.waiting[0]
    print("waiting:", call.name)
    for number, line in enumerate(call.args["options"], 1):
        print(f"   {number}. {line}")
    answer = call.args["options"][2]
    print("Lara:   ", answer)
    result = await chat.reply(call, {"choice": answer})
    print("agent:  ", result.text.strip())


if __name__ == "__main__":
    asyncio.run(main())
