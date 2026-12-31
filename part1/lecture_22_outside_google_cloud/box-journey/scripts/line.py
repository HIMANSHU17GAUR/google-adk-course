"""The island: four questions, and in the middle of it, the line to the mainland breaks.
python -m scripts.line       (needs the gate: HTTPS_PROXY=http://localhost:3128)"""

import asyncio
import os
import signal
import subprocess
import sys
import time

os.environ["HTTPS_PROXY"] = "http://localhost:3128"  # the only way to the mainland

from google.adk.agents import Agent  # noqa: E402
from google.adk.runners import InMemoryRunner  # noqa: E402

from common.shop import find_order  # noqa: E402
from common.two_brains import TwoBrains  # noqa: E402


def cable():
    return subprocess.Popen([sys.executable, "-m", "scripts.gate"], stdout=subprocess.DEVNULL)


async def main():
    agent = Agent(
        name="island_desk",
        model=TwoBrains(),
        instruction="Find orders with your tool. Answer in one short sentence.",
        tools=[find_order],
    )
    runner, line = InMemoryRunner(agent=agent, app_name="island"), cable()
    await asyncio.sleep(1)
    for n, text in enumerate(
        ["Where is order A-1001?", "And A-1002?", "And A-1001 again, please?", "And A-1002 again?"]
    ):
        if n == 1:
            line.send_signal(signal.SIGTERM)
            print("--- the storm has cut the cable ---\n")
        if n == 3:
            line = cable()
            print("--- the cable is back, and we wait 30 seconds ---\n")
            await asyncio.sleep(30)
        start = time.time()
        print("nia:", text, flush=True)
        events = await runner.run_debug(text, quiet=True)
        answer = "".join(p.text or "" for p in events[-1].content.parts if not p.thought)
        print(f"agent: {answer.strip()}  ({time.time() - start:.1f} s)\n", flush=True)
    line.terminate()


asyncio.run(main())
