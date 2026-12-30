"""The door for news. Nobody asks a question here, other programs ring: uv run python news_server.py"""

import os

import uvicorn
from dotenv import load_dotenv
from fastapi import HTTPException, Request
from google.adk.cli.fast_api import get_fast_api_app

load_dotenv()
SECRET = os.getenv("NEWS_KEY", "only-for-this-lesson")


async def who_is_ringing(request: Request) -> None:
    """Without the right key, no model is called. In Google Cloud, you use trigger_oidc_audience for that."""
    if request.headers.get("X-News-Key") != SECRET:
        raise HTTPException(status_code=401, detail="Who are you?")


app = get_fast_api_app(agents_dir="agents", web=False, trigger_sources=["pubsub", "eventarc"], trigger_auth_verifier=who_is_ringing)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("PORT", "8000")))
