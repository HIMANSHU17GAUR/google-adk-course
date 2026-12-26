"""Our own server. ADK builds it, and we add our own pages."""

import os

import uvicorn
from google.adk.cli.fast_api import get_fast_api_app

app = get_fast_api_app(
    agents_dir="agents",
    web=False,
    session_service_uri="sqlite+aiosqlite:///server.db",
    allow_origins=["https://shop.example.com"],
    max_llm_calls=20,
)


@app.get("/shop/opening-hours")
def opening_hours():
    return {"monday_to_friday": "9 to 18", "saturday": "9 to 14"}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("PORT", 8000)))
