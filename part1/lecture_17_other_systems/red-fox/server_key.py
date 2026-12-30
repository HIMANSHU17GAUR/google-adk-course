"""A door with a lock. Only companies with a key can come in: PORT=8003 uv run uvicorn server_key:app --port 8003"""

import os

from a2a.types import APIKeySecurityScheme, SecurityScheme
from dotenv import load_dotenv
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

load_dotenv()

from agents.red_fox.agent import root_agent  # noqa: E402  (after .env)

KEYS = {os.getenv("LAMP_SHOP_KEY", "only-for-this-lesson"): "Lamp Shop"}

app = to_a2a(root_agent, port=int(os.getenv("PORT", "8001")), security_schemes={
    "partner_key": SecurityScheme(api_key_security_scheme=APIKeySecurityScheme(name="X-Partner-Key", location="header"))},
    default_skill_security=[{"partner_key": []}])


async def look_at_the_key(request, call_next):
    """The card is open for everybody. For everything else, you need a key."""
    company = KEYS.get(request.headers.get("X-Partner-Key"))
    if not company and "agent-card" not in request.url.path:
        return JSONResponse({"error": "No key, or a wrong key."}, status_code=401)
    print(f"Red Fox: {company or 'somebody'} is at the door: {request.url.path}", flush=True)
    return await call_next(request)


app.add_middleware(BaseHTTPMiddleware, dispatch=look_at_the_key)
