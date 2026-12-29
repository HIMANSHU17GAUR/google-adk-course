"""First each specialist alone, then the whole team. So you know where a mistake comes from."""

import asyncio
import re
import sys

from agents.comet.team import billing, contracts, front_desk, login, technical
from scripts.helper import Talk

CASES = [(billing, "I paid twice in December, please send it back.", "R-9[34]", "pay_back"),
         (technical, "My internet is so slow in the evening!", "17|channel|devices", "check_line"),
         (contracts, "How much is the plan with 1000 Mbit?", "54[.,]9", "list_plans"),
         (login, "I forgot my password", "17|phone", "new_password")]


LOGIN = (" Somebody can't get in? Call new_password at once, without a question. Then say to which phone the link goes. "
        "Never say that you have sent something, if you haven't called the tool.")
DESK = " Never say that you connect somebody. Do it at once: call transfer_to_agent."


async def good(agent, text: str, sign: str, tool: str) -> tuple[bool, bool, str]:
    """Is the answer right? And has the right tool been used?"""
    result = await Talk(agent).say(text)
    return bool(re.search(sign, result.text, re.I)), any(tool in step for step in result.path), result.text


async def main():
    if "better" in sys.argv:
        login.instruction += LOGIN
        front_desk.instruction += DESK
    for name, whole_team in (("each one alone", False), ("the whole team", True)):
        print("\n" + name)
        for agent, text, sign, tool in CASES:
            results = await asyncio.gather(*(good(front_desk if whole_team else agent.clone(), text, sign, tool) for _ in range(10)))
            print(f"   {agent.name:<11} right answer: {sum(a for a, _, _ in results):>2} of 10   right tool: {sum(t for _, t, _ in results):>2} of 10   "
                  + next((answer[:46] for a, t, answer in results if not a or not t), ""))


if __name__ == "__main__":
    asyncio.run(main())
