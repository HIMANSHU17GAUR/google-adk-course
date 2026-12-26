"""Any program can talk to the server. Here: Python, without ADK."""

import json

import httpx

SERVER = "http://127.0.0.1:8000"
SESSION = f"{SERVER}/apps/parcel_agent/users/anna/sessions"

with httpx.Client(timeout=60) as web:
    session = web.post(SESSION, json={}).json()
    body = {
        "appName": "parcel_agent",
        "userId": "anna",
        "sessionId": session["id"],
        "newMessage": {"role": "user", "parts": [{"text": "Is A101 there?"}]},
        "streaming": True,
    }
    with web.stream("POST", f"{SERVER}/run_sse", json=body) as answer:
        for line in answer.iter_lines():
            if line.startswith("data: "):
                event = json.loads(line.removeprefix("data: "))
                for part in event.get("content", {}).get("parts", []):
                    if event.get("partial") and "text" in part:
                        print(part["text"], end="", flush=True)
print()
