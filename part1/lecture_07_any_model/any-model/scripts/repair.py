"""Two models forget the tool, as soon as there is a form. The repair."""

import asyncio
import json

from google.adk.models.lite_llm import LiteLlm

from agents.help_desk.agent import root_agent
from scripts.helper import ask
from scripts.models import DEEPSEEK, GLM, ToolFirst

TICKET = "Hi, our machine K-104 stopped this morning. Do you have to send somebody?"


async def one(kind, model):
    result = await ask(root_agent.clone(update={"model": kind(model=model)}), TICKET)
    answer = json.loads(result.text)
    return (f"{kind.__name__:10} {model.split('/')[-1]:25} tool: "
            f"{'get_machine' in result.tools!s:6} {answer['next_step']:11} {answer['text'][:46]}")


async def main():
    jobs = [one(kind, model) for kind in (LiteLlm, ToolFirst)
            for model in (DEEPSEEK, GLM) for _ in range(3)]
    for line in await asyncio.gather(*jobs):
        print(line)


asyncio.run(main())
