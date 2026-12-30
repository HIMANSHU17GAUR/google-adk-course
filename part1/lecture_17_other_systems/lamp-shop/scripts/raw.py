"""The same question without any agent on our side. One HTTP request, and we look at everything that comes back."""

import json
import sys
import uuid

import httpx


def ask(text: str, url="http://localhost:8001") -> dict:
    message = {"messageId": str(uuid.uuid4()), "role": "ROLE_USER", "parts": [{"text": text}]}
    body = {"jsonrpc": "2.0", "id": 1, "method": "SendMessage", "params": {"message": message}}
    return httpx.post(url, json=body, headers={"A2A-Version": "1.0"}, timeout=60).json()


def shorter(data):
    """Leaves out long signatures, so that a person can read it."""
    if isinstance(data, dict):
        return {key: shorter(value) for key, value in data.items() if key not in ("metadata", "messageId", "timestamp")}
    return [shorter(value) for value in data] if isinstance(data, list) else data


if __name__ == "__main__":
    task = ask(" ".join(sys.argv[1:]) or "Where is parcel RF-4471?")["result"]["task"]
    print("--- the task\n" + json.dumps(shorter({key: task[key] for key in ("id", "contextId", "status", "artifacts")}), indent=1))
    print("--- the history")
    for message in shorter(task["history"]):
        for part in message["parts"]:
            print(f"{message['role']}: {json.dumps(part.get('data') or part['text'])}")
