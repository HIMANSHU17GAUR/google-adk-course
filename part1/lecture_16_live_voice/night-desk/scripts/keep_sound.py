"""The call can be saved as sound. Think about the law and about your guests before you do it."""

import asyncio

from google.adk.agents.run_config import RunConfig
from google.adk.artifacts import InMemoryArtifactService
from google.adk.sessions import InMemorySessionService

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say


async def main():
    for keep in False, True:
        print(f"--- save_live_blob={keep}")
        sessions, artifacts = InMemorySessionService(), InMemoryArtifactService()
        phone = Phone(root_agent, config=RunConfig(save_live_blob=keep), sessions=sessions, artifacts=artifacts, quiet=True)
        await phone.call(say("breakfast"))
        session = await sessions.get_session(app_name="hotel", user_id="guest", session_id="call")
        for event in session.events:
            for who, words in ("guest", event.input_transcription), ("desk", event.output_transcription):
                if words and words.text:
                    print(f"  saved text   {who:<6}{words.text.strip()}")
        for name in await artifacts.list_artifact_keys(app_name="hotel", user_id="guest", session_id="call"):
            part = await artifacts.load_artifact(app_name="hotel", user_id="guest", session_id="call", filename=name)
            print(f"  saved sound  {name}  {len(part.inline_data.data) / 1000:.0f} KB")


if __name__ == "__main__":
    asyncio.run(main())
