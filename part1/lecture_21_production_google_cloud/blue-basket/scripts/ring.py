"""Rings like Pub/Sub does: python -m scripts.ring "How is the payments service?"   (WORD=... = with another word)"""

import base64
import os
import sys

import httpx

HOME = "http://localhost:8055/apps/company_desk"
data = base64.b64encode(sys.argv[1].encode()).decode()  # Pub/Sub packs the text like this
letter = {"message": {"data": data, "messageId": "1"}, "subscription": "every-morning"}
head = {"authorization": "Bearer " + os.getenv("WORD", "only-for-practice")}

with httpx.Client(timeout=60) as web:
    r = web.post(f"{HOME}/trigger/pubsub", json=letter, headers=head)
    print(r.status_code, r.text)
    if r.status_code == 200:  # the answer isn't in the reply. It's in the chat.
        chats = web.get(f"{HOME}/users/every-morning/sessions").json()
        last = max(chats, key=lambda c: c["lastUpdateTime"])["id"]
        for e in web.get(f"{HOME}/users/every-morning/sessions/{last}").json()["events"]:
            for part in e["content"]["parts"]:
                if "text" in part:
                    print(f"{e['author']}: {part['text']}")
