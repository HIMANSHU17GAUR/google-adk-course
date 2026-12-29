"""The rules of a garden club, as PDF, Word, Excel and CSV. Which file can the agent read, and in which way?"""

import asyncio
import mimetypes
from pathlib import Path

from google.adk.artifacts import InMemoryArtifactService
from google.adk.plugins.save_files_as_artifacts_plugin import SaveFilesAsArtifactsPlugin
from google.adk.tools.load_artifacts_tool import LoadArtifactsTool
from google.genai import types

from agents.garden_helper.agent import root_agent
from scripts.helper import Shop

QUESTION = "These are the rules of my garden club. How high may my hedge be? If you cannot read the file, say so."
RIGHT = {"rules.pdf": "1.25", "rules.docx": "1.3", "rules.xlsx": "1.35", "rules.csv": "1.4"}


async def main():
    for name in ("in the message", "in the drawer", "in the drawer, with spreadsheets"):
        drawer, tool = "drawer" in name, LoadArtifactsTool(enable_spreadsheet_parsing="spreadsheets" in name)
        agent = root_agent.clone(update={"instruction": "Answer in one short sentence.", "tools": [tool] if drawer else []})
        print("\n" + name)
        for file, right in RIGHT.items():
            data = types.Blob(data=Path("data/papers", file).read_bytes(), mime_type=mimetypes.guess_type(file)[0], display_name=file)
            shop = Shop(agent, files=InMemoryArtifactService(), plugins=[SaveFilesAsArtifactsPlugin()] if drawer else [])
            try:
                text = (await shop.say("nora", file, QUESTION, types.Part(inline_data=data))).text
            except Exception as error:
                text = f"{type(error).__name__}: {error}"
            print(f"   {'yes' if right in text else 'NO '}  {file:<11} {' '.join(text.split())[:88]}")


if __name__ == "__main__":
    asyncio.run(main())
