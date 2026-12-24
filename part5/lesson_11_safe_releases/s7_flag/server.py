"""A small server with StayDesk. uvicorn server:app --port 8130"""

import os

from desk import root_agent
from fastapi import FastAPI
from google.adk.runners import InMemoryRunner

app = FastAPI()
runner = InMemoryRunner(agent=root_agent)


@app.get("/ask")
async def ask(guest: str, text: str):
    events = await runner.run_debug(
        text, user_id=guest, session_id=guest, quiet=True
    )
    said = events[-1].content.parts[0].text
    return {"said": said, "process": os.getpid()}
