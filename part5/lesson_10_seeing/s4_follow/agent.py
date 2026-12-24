"""Process 2: the agent. It goes on with the trace it is given."""

import seeing
from desk import runner
from fastapi import FastAPI
from google.genai import types
from pydantic import BaseModel

seeing.start("agent")
app = FastAPI(telemetry={"operation_spans": False})


class Said(BaseModel):
    guest: str
    text: str


@app.get("/health")
def health():
    return {"alive": True}


@app.post("/ask")
async def ask(said: Said):
    """FastAPI has already read the header traceparent."""
    chat = await runner.session_service.create_session(
        app_name="staydesk", user_id=said.guest
    )
    text = ""
    async for event in runner.run_async(
        user_id=said.guest,
        session_id=chat.id,
        new_message=types.UserContent(said.text),
    ):
        for part in event.content.parts if event.content else []:
            text = part.text or text
    return {"text": text}
