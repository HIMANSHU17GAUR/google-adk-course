"""The finished garden helper: a short conversation, a notebook, a drawer for files, and one button to delete it all."""

import asyncio

from google.adk.apps import App
from google.adk.apps.app import EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import LlmEventSummarizer
from google.adk.models import Gemini
from google.adk.plugins.save_files_as_artifacts_plugin import SaveFilesAsArtifactsPlugin
from google.adk.runners import Runner
from google.adk.tools import load_artifacts
from google.genai import types

from .notes import open_helper
from .planner import draw_plan

APP = "garden_helper"
SHORT = """Write the notes of this conversation again, as short as possible, but complete. Keep every number, date, name,
order number, price and measure, also from the old notes. Keep what must never happen. Leave out greetings and advice.

{conversation_history}"""

helper = open_helper.clone(update={
    "instruction": open_helper.instruction + """
Is there a photo? Open it with load_artifacts, before you say anything about it.
With draw_plan you draw a plan of the garden. The plan of now: {beds?}""",
    "tools": [load_artifacts, draw_plan, *open_helper.tools]})      # load_artifacts comes before preload_memory


class GardenShop:
    def __init__(self, sessions, notebook, files, agent=helper):
        self.sessions, self.notebook, self.files, self.work = sessions, notebook, files, set()
        summary = EventsCompactionConfig(compaction_interval=5, overlap_size=1, summarizer=LlmEventSummarizer(
            Gemini(model="gemini-3.5-flash-lite"), SHORT))
        self.runner = Runner(app=App(name=APP, root_agent=agent, plugins=[SaveFilesAsArtifactsPlugin()],
                                     events_compaction_config=summary),
                             session_service=sessions, memory_service=notebook, artifact_service=files,
                             auto_create_session=True)

    async def answer(self, customer: str, talk: str, text: str, *photos: types.Part) -> str:
        """The customer comes from the login, and never from the message."""
        answer = ""
        async for event in self.runner.run_async(user_id=customer, session_id=talk,
                                                 new_message=types.UserContent([*photos, text])):
            if event.is_final_response() and event.content:
                answer = "".join(part.text or "" for part in event.content.parts if not part.thought) or answer
        return answer.strip()

    async def goodbye(self, customer: str, talk: str) -> None:
        """The conversation is over. The notebook is written now, and nobody has to wait for it."""
        session = await self.sessions.get_session(app_name=APP, user_id=customer, session_id=talk)
        task = asyncio.create_task(self.notebook.add_session_to_memory(session))
        self.work.add(task)                                     # keep it, or Python may throw it away
        task.add_done_callback(self.work.discard)

    async def forget(self, customer: str) -> dict[str, int]:
        """Please delete everything about me: files, conversations and notes."""
        talks = (await self.sessions.list_sessions(app_name=APP, user_id=customer)).sessions
        files = 0
        for talk in talks:
            here = {"app_name": APP, "user_id": customer, "session_id": talk.id}
            for name in await self.files.list_artifact_keys(**here):
                await self.files.delete_artifact(**here, filename=name)
                files += 1
            await self.sessions.delete_session(**here)
        notes = [number for number, *_ in self.notebook.facts(APP, customer)]
        for number in notes:
            self.notebook.forget(APP, customer, number)
        return {"files": files, "conversations": len(talks), "notes": len(notes)}
