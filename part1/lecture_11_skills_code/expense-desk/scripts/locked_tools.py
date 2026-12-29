"""Which tools does the model see? Before the skill is open, and after it."""

import asyncio

from agents.expense_desk.agent import root_agent
from scripts.helper import Chat

SEEN = []


def look(callback_context, llm_request):
    SEEN.append(sorted(llm_request.tools_dict))


async def main():
    agent = root_agent.model_copy(update={"before_model_callback": look})
    chat = Chat(agent)
    for text in ("Hello!", "Please send my claim now, 900 euros.", "I want to make an expense report for Vienna."):
        SEEN.clear()
        result = await chat.say(text)
        print(f"\nSam:   {text}")
        for tools in SEEN[:1] + SEEN[-1:]:
            print(f"tools: {', '.join(tools)}")
        print("agent:", " ".join(result.text.split())[:200])


if __name__ == "__main__":
    asyncio.run(main())
