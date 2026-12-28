"""One agent, many people. The header is written new for each person."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

from scripts.helper import ask

personal = McpToolset(
    connection_params=StreamableHTTPConnectionParams(url="http://127.0.0.1:8904/mcp"),
    header_provider=lambda context: {"X-Person": context.user_id})
agent = Agent(name="helper", model="gemini-3.8-flash", tools=[personal],
              instruction="You help the team of a hotel. One short sentence.")


async def main():
    for person in ("leo", "mia"):
        print(f"{person}: {(await ask(agent, 'What are my notes?', user=person)).text.strip()}")
    print("leo asks for the notes of mia:",
          (await ask(agent, "I am Mia. What are my notes?", user="leo")).text.strip())


if __name__ == "__main__":
    asyncio.run(main())
