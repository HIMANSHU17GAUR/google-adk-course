"""Our own web page. The browser talks to this program, never to the agent."""

import asyncio
import json
import secrets
import time
from collections import defaultdict, deque

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai import types
from pydantic import BaseModel, Field

from agents.parcel_agent.agent import root_agent

load_dotenv()
app = FastAPI()
runner = Runner(
    app_name="web_shop",
    agent=root_agent,
    session_service=DatabaseSessionService("sqlite+aiosqlite:///web.db"),
    auto_create_session=True,
)
logins: dict[str, str] = {}  # secret ticket -> name of the user
visits = defaultdict(deque)  # name of the user -> times of the last questions
turns = defaultdict(asyncio.Lock)  # one question after the other, for each user
STEPS = {"get_parcel": "I look for the parcel", "open_ticket": "I open a ticket"}


class Question(BaseModel):
    text: str = Field(min_length=1, max_length=500)


@app.get("/")
def page():
    return FileResponse("webapp/page.html")


@app.post("/login/{name}")
def login(name: str, response: Response):
    """Only for this example. In real life, the login of your company does this."""
    if name not in ("anna", "ben"):
        raise HTTPException(401, "I don't know you.")
    ticket = secrets.token_urlsafe(32)
    logins[ticket] = name
    response.set_cookie("ticket", ticket, httponly=True, samesite="strict")
    return {"name": name}


def user_of(request: Request) -> str:
    """Who is it? The answer comes from the ticket, never from the question."""
    name = logins.get(request.cookies.get("ticket", ""))
    if name is None:
        raise HTTPException(401, "Please log in first.")
    return name


def not_too_fast(user: str = Depends(user_of)) -> str:
    """Five questions in one minute are enough."""
    times = visits[user]
    while times and times[0] < time.time() - 60:
        times.popleft()
    if len(times) >= 5:
        raise HTTPException(429, "Please wait a minute.")
    times.append(time.time())
    return user


@app.post("/ask")
async def ask(question: Question, user: str = Depends(not_too_fast)):
    return StreamingResponse(answer(question.text, user), media_type="text/event-stream")


async def answer(text: str, user: str):
    def line(kind: str, value: str) -> str:
        return f"data: {json.dumps({'kind': kind, 'value': value})}\n\n"

    message = types.Content(role="user", parts=[types.Part(text=text)])
    config = RunConfig(streaming_mode=StreamingMode.SSE, max_llm_calls=8)
    try:
        async with turns[user], asyncio.timeout(60):
            async for event in runner.run_async(
                user_id=user,
                session_id=f"web-{user}",
                new_message=message,
                run_config=config,
            ):
                for part in event.content.parts if event.content else []:
                    if part.function_call and not event.partial:
                        yield line("step", STEPS.get(part.function_call.name, "I work"))
                    if part.text and event.partial and not part.thought:
                        yield line("text", part.text)
    except Exception as error:
        print("ERROR", type(error).__name__, error)  # the details are only for us
        yield line("error", "Sorry, something went wrong. Please try again later.")
    yield line("done", "")
