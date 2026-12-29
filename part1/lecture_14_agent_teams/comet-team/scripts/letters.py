"""What does ADK add to the letter? And what does a specialist see of the conversation?"""

import asyncio
import sys

from google.adk.plugins.base_plugin import BasePlugin

from agents.comet.team import front_desk
from scripts.helper import Talk, nice


class Reader(BasePlugin):
    """Prints the first letter to an agent."""
    done = ()

    async def before_model_callback(self, *, callback_context, llm_request):
        name = callback_context.agent_name
        if name in self.done or name not in sys.argv:
            return
        self.done += (name,)
        print(f"\n===== the letter to {name}")
        print("tools:", [f.name for tool in llm_request.config.tools for f in tool.function_declarations])
        if name == "front_desk":
            for line in filter(None, llm_request.config.system_instruction.split("\n")):
                print(nice(line))
        for content in llm_request.contents:
            for part in content.parts:
                print(nice(f"{content.role}: {part.text}")[:330])


async def main():
    talk = Talk(front_desk, plugins=[Reader("reader")])
    await talk.say("Hi, it's Lena. My bill is wrong.")


if __name__ == "__main__":
    asyncio.run(main())
