"""The same tools in another order. Does the photo really reach the model?"""

import asyncio

from google.adk.artifacts import InMemoryArtifactService
from google.adk.plugins.base_plugin import BasePlugin
from google.adk.plugins.save_files_as_artifacts_plugin import SaveFilesAsArtifactsPlugin
from google.adk.tools import load_artifacts, preload_memory

from agents.garden_helper.agent import root_agent
from agents.garden_helper.notebook import Notebook
from scripts.helper import APP, Shop
from scripts.year import LEAF

INSTRUCTION = """You are the helper of a small garden shop. Answer in one or two sentences.
Is there a photo? Open it with load_artifacts, before you say anything about it."""


class Watcher(BasePlugin):
    """Is there a picture in the letter to the model?"""
    seen = False

    async def before_model_callback(self, *, callback_context, llm_request):
        self.seen |= any(part.inline_data for content in llm_request.contents for part in content.parts)


async def one(tools) -> tuple[bool, int, str]:
    notebook, watcher = Notebook(":memory:"), Watcher("watcher")
    await notebook.write(APP, "nora", "Nora has a dog, Balu.")
    agent = root_agent.clone(update={"tools": tools, "instruction": INSTRUCTION})
    shop = Shop(agent, memory=notebook, files=InMemoryArtifactService(), plugins=[SaveFilesAsArtifactsPlugin(), watcher])
    result = await shop.say("nora", "july", "What is wrong with my tomato?", LEAF)
    return watcher.seen, result.tools.count("load_artifacts"), " ".join(result.text.split())


async def main():
    for name, tools in (("preload_memory, load_artifacts", [preload_memory, load_artifacts]),
                        ("load_artifacts, preload_memory", [load_artifacts, preload_memory])):
        seen, opened, texts = zip(*await asyncio.gather(*(one(tools) for _ in range(10))))
        print(f"\ntools=[{name}]   the photo arrives: {sum(seen)} of 10   opened {sum(opened)} times")
        for text in texts[:3]:
            print("   ", text[:104])


if __name__ == "__main__":
    asyncio.run(main())
