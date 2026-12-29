"""Three photos, and six small questions. What do the photos cost, if they stay in the conversation?"""

import asyncio
import shutil
from pathlib import Path

from google.adk.artifacts import FileArtifactService
from google.adk.plugins.save_files_as_artifacts_plugin import SaveFilesAsArtifactsPlugin
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.adk.tools import load_artifacts
from google.genai import types

from agents.garden_helper.agent import root_agent
from scripts.helper import Shop

PHOTOS = [types.Part(inline_data=types.Blob(data=file.read_bytes(), mime_type="image/jpeg", display_name=file.name))
          for file in sorted(Path("data/photos").glob("*.jpg"))]
QUESTIONS = ["What is wrong with my three plants?", "Thank you! Do you have basil?", "What does it cost?",
             "And a snapdragon?", "Something for the shade, too?", "And what was on the tomato leaf again?"]


async def main():
    for name in ("the photos stay in the conversation", "the photos go into the drawer for files"):
        shutil.rmtree("files", ignore_errors=True)
        Path("talk.db").unlink(missing_ok=True)
        drawer = "drawer" in name
        agent = root_agent.clone(update={"tools": [*root_agent.tools, load_artifacts]}) if drawer else root_agent
        shop = Shop(agent, sessions=SqliteSessionService("talk.db"), files=FileArtifactService("files"),
                    plugins=[SaveFilesAsArtifactsPlugin()] if drawer else [])
        print("\n" + name)
        total = 0
        for number, question in enumerate(QUESTIONS):
            result = await shop.say("nora", "leaf", question, *(PHOTOS if number == 0 else []))
            total += sum(result.tokens)
            print(f"   {sum(result.tokens):>6,} tokens  {question[:38]:<39} {' '.join(result.text.split())[:50]}")
        print(f"   {total:>6,} tokens together, and the file with the conversation has {Path('talk.db').stat().st_size / 1000:,.0f} KB")


if __name__ == "__main__":
    asyncio.run(main())
