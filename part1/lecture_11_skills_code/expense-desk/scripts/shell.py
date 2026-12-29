"""The agent may use a few commands of the terminal, and a person says yes or no to each one."""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from google.adk.tools.bash_tool import BashToolPolicy, ExecuteBashTool

from scripts.helper import Chat

POLICY = BashToolPolicy(allowed_command_prefixes=("ls", "wc", "grep", "sort"), timeout_seconds=10,
                        max_file_size_bytes=0)
shell = ExecuteBashTool(workspace=Path("receipts").absolute(), policy=POLICY)
agent = Agent(name="clerk", model="gemini-3.8-flash", tools=[shell],
              instruction="You answer questions about the files in your folder. Pipes and > don't work here.")


async def main():
    chat = Chat(agent)
    while (question := input("\nyou:   ")) != "bye":
        result = await chat.say(question)
        while result.waiting:
            command = result.waiting[0].args["originalFunctionCall"]["args"]["command"]
            yes = input(f"it wants: {command}\nyes or no? ") == "yes"
            result = await chat.reply(result.waiting[0], {"confirmed": yes})
        for answer in result.answers:
            print("tool: ", (answer.get("error") or answer.get("stdout") or "nothing").strip()[:100])
        print("agent:", result.text.strip())


if __name__ == "__main__":
    asyncio.run(main())
