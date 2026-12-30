"""Our own telephone: a web page, and a small server between the page and the agent."""

import asyncio
import uuid
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from google.adk.agents.live_request_queue import LiveRequestQueue
from google.adk.agents.run_config import RunConfig
from google.adk.apps import App
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

load_dotenv()
from agents.night_desk.agent import root_agent  # noqa: E402  (after .env)

runner = Runner(app=App(name="hotel", root_agent=root_agent), session_service=InMemorySessionService(), auto_create_session=True)
app = FastAPI()


@app.get("/")
def page() -> HTMLResponse:
    return HTMLResponse(Path("web/phone.html").read_text())


@app.websocket("/call")
async def call(socket: WebSocket):
    await socket.accept()
    queue = LiveRequestQueue()

    async def from_guest():
        while True:
            sound = await socket.receive_bytes()
            queue.send_realtime(types.Blob(mime_type="audio/pcm;rate=16000", data=sound))

    async def to_guest():
        async for event in runner.run_live(user_id="guest", session_id=str(uuid.uuid4()), live_request_queue=queue,
                                           run_config=RunConfig(session_resumption=types.SessionResumptionConfig())):
            if event.interrupted:
                await socket.send_json({"stop": True})
            for part in (event.content.parts or []) if event.content else []:
                if part.inline_data:
                    await socket.send_bytes(part.inline_data.data)
            for who, words in ("guest", event.input_transcription), ("desk", event.output_transcription):
                if words and words.finished and words.text:
                    await socket.send_json({"who": who, "text": words.text.strip()})

    both = [asyncio.create_task(from_guest()), asyncio.create_task(to_guest())]
    try:
        done, _ = await asyncio.wait(both, return_when=asyncio.FIRST_COMPLETED)
        for task in done:
            task.result()
    except WebSocketDisconnect:
        pass                             # the guest has hung up
    finally:
        queue.close()                    # always, or the line stays open
        for task in both:
            task.cancel()
