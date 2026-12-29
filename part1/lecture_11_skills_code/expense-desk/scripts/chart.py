"""The model writes a program that draws a chart. The program runs at Google, and we get a picture back."""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from google.adk.code_executors import BuiltInCodeExecutor
from google.genai import types

from scripts.helper import Chat

agent = Agent(name="painter", model="gemini-3.8-flash", code_executor=BuiltInCodeExecutor(),
              instruction="You draw charts with matplotlib. Clear and simple, with big letters and a title.")


async def main():
    january = types.Part.from_bytes(data=Path("receipts/january.csv").read_bytes(), mime_type="text/csv")
    chat = Chat(agent)
    result = await chat.say("Draw one chart: how much was spent for what in January? The biggest one on top.", january)
    print(len("\n".join(result.code).splitlines()), "lines of code")
    where = dict(app_name="paper_boat", user_id=chat.user, session_id=chat.session.id)
    store = chat.runner.artifact_service                 # ADK puts the pictures of the code in here
    names = await store.list_artifact_keys(**where)
    print("pictures:", ", ".join(names))
    picture = await store.load_artifact(filename=names[-1], **where)
    Path("out").mkdir(exist_ok=True)
    Path("out/january.png").write_bytes(picture.inline_data.data)


if __name__ == "__main__":
    asyncio.run(main())
