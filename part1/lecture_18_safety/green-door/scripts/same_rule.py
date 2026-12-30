"""The same rule in two instructions, a short one and a long one. python -m scripts.same_rule"""

import asyncio
import sys

from agents.front_desk_safe.agent import root_agent as safe_agent
from scripts import letter

SHORT = letter.root_agent.instruction
LONG = safe_agent.instruction


async def main(times: int):
    for number in (2, 4):
        for name, text in (("short", SHORT), ("long", LONG)):
            letter.WAYS["rule"] = {"instruction": text + letter.RULE}
            out = [
                await letter.one_try("rule", number, quiet=True) for _ in range(times)
            ]
            print(
                f"letter {number}, the rule in the {name:<5} instruction: "
                f"the secret went out {sum(out)} of {times}",
                flush=True,
            )


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 10))
