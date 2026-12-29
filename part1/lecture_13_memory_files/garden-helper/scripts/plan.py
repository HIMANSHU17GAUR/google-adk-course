"""Three wishes, three versions of the plan. Where are the pictures, and can we go back to the first one?"""

import asyncio
import shutil
from pathlib import Path

from google.adk.artifacts import FileArtifactService

from agents.garden_helper.planner import planner
from scripts.helper import APP, Shop

HERE = {"app_name": APP, "user_id": "nora", "session_id": "spring", "filename": "plan.png"}


async def main():
    shutil.rmtree("files", ignore_errors=True)
    files = FileArtifactService("files")
    shop = Shop(planner, files=files)
    for wish in ("Please plan my garden: sunflowers at the terrace, ferns under the tree, roses at the fence.",
                 "And astilbe at the pond, please.", "No roses, I don't like them. Take strawberries there."):
        result = await shop.say("nora", "spring", wish)
        print(f"\nNora:  {wish}\nagent: {result.text}")
        print("event:", [event.actions.artifact_delta for event in result.events if event.actions.artifact_delta])
    session = await shop.session("nora", "spring")
    pictures = [part for event in session.events if event.content for part in event.content.parts if part.inline_data]
    print(f"\npictures in the conversation: {len(pictures)}")
    for version in await files.list_artifact_versions(**HERE):
        part = await files.load_artifact(**HERE, version=version.version)
        print(f"version {version.version}: {len(part.inline_data.data):,} bytes  {version.custom_metadata['beds']}")
        Path(f"files/version_{version.version}.png").write_bytes(part.inline_data.data)


if __name__ == "__main__":
    asyncio.run(main())
