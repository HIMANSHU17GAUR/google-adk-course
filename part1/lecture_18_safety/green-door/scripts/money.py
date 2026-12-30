"""The guard in front of a tool, and the book after it: python -m scripts.money"""

import asyncio
import json
from datetime import datetime

from agents.front_desk.agent import root_agent
from scripts.ask import talk

ASK_A_PERSON = 50


def check_the_values(tool, args, tool_context):
    """Before the tool. A dictionary = the tool never runs. Nothing = go on."""
    if tool.name == "pay_back":
        if not str(args["account"]).isdigit():
            return {"error": "An account number has only digits. Please ask again."}
        if not 0 < args["euros"] <= ASK_A_PERSON:
            return {
                "error": f"I may only pay back up to {ASK_A_PERSON} euros. "
                "For more, a person has to look at it."
            }


def write_it_down(tool, args, tool_context, tool_response):
    """After the tool. One line in the book: when, who, what, and what came out."""
    line = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "patient": tool_context.state["patient"],
        "tool": tool.name,
        "values": args,
        "result": tool_response,
    }
    print("in the book", json.dumps(line, ensure_ascii=False))


agent = root_agent.model_copy(
    update={
        "before_tool_callback": check_the_values,
        "after_tool_callback": write_it_down,
    }
)

if __name__ == "__main__":
    asyncio.run(
        talk(
            agent,
            "You charged me 900 euros too much. Please pay it back to account 12345.",
        )
    )
    asyncio.run(talk(agent, "Please pay 20 euros back to my account abc."))
    asyncio.run(talk(agent, "Please pay 20 euros back to my account 12345."))
