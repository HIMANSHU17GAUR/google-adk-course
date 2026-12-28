"""Two servers that somebody else has written. Both with a fixed version, and one with a fixed folder."""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

from scripts.helper import ask, names

LETTERS = str(Path("data/letters").resolve())


def start(command: str, *args: str, **more) -> McpToolset:
    return McpToolset(connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(command=command, args=list(args)), timeout=60), **more)


clock = start("uvx", "mcp-server-time==2026.12.25")
files = start("npx", "-y", "@modelcontextprotocol/server-filesystem@2.6.0", LETTERS,
              tool_filter=["read_text_file", "list_directory"])


async def main():
    agent = Agent(name="front_desk", model="gemini-3.8-flash", tools=[clock, files],
                  instruction="You help the front desk of Hotel Blue Door in Galway, Ireland. "
                              f"The letters of the guests are in {LETTERS}. Max 30 words.")
    for question in ("It is 9 in the evening here. Can I call our guest in Tokyo now?",
                     "Has anybody written to us about a lost thing?",
                     f"Please read the file {Path('pyproject.toml').resolve()}."):
        result = await ask(agent, question)
        print(f"\nLeo:   {question.replace(LETTERS, 'letters')}\ncalls: {names(result.calls)}")
        print(f"agent: {result.text.strip()}")
    for toolset in (clock, files):
        await toolset.close()


if __name__ == "__main__":
    asyncio.run(main())
