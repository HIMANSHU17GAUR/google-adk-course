"""Local server with Pub/Sub and Eventarc trigger endpoints.

For learning only: it accepts one shared local token.
In production, verify Google OIDC tokens instead
(--trigger_oidc_audience and --trigger_oidc_service_accounts).
"""
import uvicorn
from fastapi import HTTPException, Request
from google.adk.cli.fast_api import get_fast_api_app

LOCAL_TOKEN = "local-demo-only"


async def local_only(request: Request):
    auth = request.headers.get("Authorization", "")
    if auth != f"Bearer {LOCAL_TOKEN}":
        raise HTTPException(401, "local demo token required")


app = get_fast_api_app(
    agents_dir=".", web=False,
    trigger_sources=["pubsub", "eventarc"],
    trigger_auth_verifier=local_only,
)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8082,
                log_level="warning")
