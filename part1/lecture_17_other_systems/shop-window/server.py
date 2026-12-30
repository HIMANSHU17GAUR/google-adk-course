"""The shop window: uv run uvicorn server:app --port 8020"""

from pathlib import Path

from ag_ui_adk import ADKAgent, add_adk_fastapi_endpoint
from dotenv import load_dotenv
from fastapi import Body, FastAPI
from fastapi.responses import HTMLResponse

load_dotenv()

from agents.lamp_maker.agent import root_agent  # noqa: E402  (after .env)
from screens import ask  # noqa: E402

app = FastAPI()
window = ADKAgent(adk_agent=root_agent, app_name="shop_window", user_id="guest", use_in_memory_services=True)
add_adk_fastapi_endpoint(app, window, path="/agent")


@app.get("/")
def page() -> HTMLResponse:
    return HTMLResponse(Path("page.html").read_text())


@app.get("/cards")
def cards() -> HTMLResponse:
    return HTMLResponse(Path("cards.html").read_text())


@app.post("/cards")
async def cards_answer(text: str = Body(), session: str = Body()) -> dict:
    return await ask(text, session)
