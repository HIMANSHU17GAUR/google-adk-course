"""An agent that starts without a person. This is the server: python -m scripts.events
Then the clock rings: python -m scripts.ring "How is the payments service?" """

import uvicorn
from fastapi import HTTPException
from google.adk.cli.fast_api import get_fast_api_app

WORD = "Bearer only-for-practice"  # on Google Cloud: a letter that Google has signed


async def guard(request):
    if request.headers.get("authorization") != WORD:
        raise HTTPException(401, "I don't know you")  # "return False" would let everybody in!


app = get_fast_api_app(
    agents_dir="agents",
    web=False,
    session_service_uri="sqlite+aiosqlite:///events.db",
    trigger_sources=["pubsub"],
    trigger_auth_verifier=guard,
)
if __name__ == "__main__":
    uvicorn.run(app, port=8055, log_level="warning")
