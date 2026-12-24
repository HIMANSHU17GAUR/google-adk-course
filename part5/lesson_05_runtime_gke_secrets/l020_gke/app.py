"""An example: the three small pages that staydesk.yaml asks for.

StayDesk does not have them yet. Start the server like this:
    uvicorn app:app --port 8080
"""

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

app = FastAPI()
answering_now = set()  # chats that wait for an answer


@app.get("/health")
def health():
    """Is this program alive? Never ask the model here."""
    return {"status": "ok"}


@app.get("/ready")
def ready():
    """Is this pod ready? Never ask the shared database here."""
    return {"status": "ok"}


@app.get("/metrics", response_class=PlainTextResponse)
def metrics():
    return (
        "# TYPE staydesk_answers_running gauge\n"
        f"staydesk_answers_running {len(answering_now)}\n"
    )
