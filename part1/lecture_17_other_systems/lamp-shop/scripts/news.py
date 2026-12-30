"""Red Fox sends news, like Pub/Sub does it: uv run python -m scripts.news parcel_news van damaged"""

import base64
import json
import sys
import time

import httpx

NEWS = {
    "van": ("101", {"parcel": "RF-4471", "kind": "on_the_van", "text": "The parcel is on the van now."}),
    "damaged": ("102", {"parcel": "RF-4471", "kind": "damaged", "text": "The box fell off a shelf. The lamp is broken."}),
    "address": ("103", {"parcel": "RF-4472", "kind": "address_missing", "text": "The house number is missing. We need it until tomorrow, 6 pm."}),
}


def send(agent: str, name: str, key: str = "only-for-this-lesson"):
    number, news = NEWS[name]
    body = {"message": {"data": base64.b64encode(json.dumps(news).encode()).decode(), "messageId": number},
            "subscription": "projects/my-adk-project/subscriptions/parcel-news"}
    start = time.time()
    answer = httpx.post(f"http://localhost:8000/apps/{agent}/trigger/pubsub", json=body, headers={"X-News-Key": key}, timeout=60)
    print(f"news {number} {name:<8} -> {answer.status_code} {answer.text[:90]}   after {time.time() - start:.1f} seconds")


if __name__ == "__main__":
    for name in sys.argv[2:]:
        send(sys.argv[1], name)
