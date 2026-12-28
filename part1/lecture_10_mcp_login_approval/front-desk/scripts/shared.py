"""Two agents, one notebook. The front desk writes, and the cleaning team reads."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

from notes_server.server import FILE
from scripts.helper import ask, names


def notebook(key: str, **more) -> McpToolset:
    return McpToolset(connection_params=StreamableHTTPConnectionParams(
        url="http://127.0.0.1:8901/mcp", headers={"Authorization": f"Bearer {key}"}), **more)


async def main():
    FILE.write_text("[]")
    desk = Agent(name="front_desk", model="gemini-3.8-flash", tools=[notebook("blue-door-123")],
                 instruction="You help the front desk of a hotel. One short sentence.")
    cleaning = Agent(name="cleaning", model="gemini-3.8-flash",
                     tools=[notebook("blue-door-123", tool_filter=["list_notes"])],
                     instruction="You help the cleaning team of a hotel. One short sentence.")
    for name, agent, text in (("Leo, front desk", desk, "Room 12 needs a second pillow."),
                              ("Mia, cleaning", cleaning, "What is new for me?"),
                              ("Mia, cleaning", cleaning, "Write down: room 3 has no towels.")):
        result = await ask(agent, text)
        print(f"{name}: {text}\n   {names(result.calls)} {result.text.strip()}\n")
    stranger = notebook("open-please")
    try:
        await stranger.get_tools()
    except Exception as error:
        print("a wrong key:", type(error).__name__, str(error)[:200])


asyncio.run(main())
