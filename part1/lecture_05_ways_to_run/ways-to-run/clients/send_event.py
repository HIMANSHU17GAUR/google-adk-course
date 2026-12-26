"""Plays the messaging system: packs a file into a message, and sends it."""

import base64
import os
import sys
from pathlib import Path

import httpx

agent, message_id = sys.argv[1], sys.argv[2]
data = base64.b64encode(Path("data/complaint.json").read_bytes()).decode()
answer = httpx.post(
    f"http://127.0.0.1:8000/apps/{agent}/trigger/pubsub",
    headers={"X-Shop-Secret": os.environ.get("SHOP_SECRET", "")},
    json={
        "message": {"messageId": message_id, "data": data},
        "subscription": "projects/my-adk-project/subscriptions/complaints",
    },
    timeout=60,
)
print(answer.status_code, answer.text)
