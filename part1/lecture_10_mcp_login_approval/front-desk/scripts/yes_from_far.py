"""The agent runs on a server. The question comes from one program, and the yes comes from another one."""

import json
import sys

import httpx

SERVER = "http://127.0.0.1:8000"
PLACE = {"app_name": "front_desk", "user_id": "leo", "session_id": "today"}


def send(part: dict) -> list[dict]:
    message = {"role": "user", "parts": [part]}
    answer = httpx.post(f"{SERVER}/run", json=PLACE | {"new_message": message}, timeout=90)
    if answer.is_error:
        sys.exit(f"error {answer.status_code}: {answer.text}")
    return answer.json()


def show(events: list[dict]) -> None:
    for event in events:
        for part in (event.get("content") or {}).get("parts", []):
            if text := part.get("text"):
                print("agent:  ", text.strip())
            call = part.get("functionCall")
            if call and call["name"] == "adk_request_confirmation":
                wants = call["args"]["originalFunctionCall"]
                print("waiting:", wants["name"], json.dumps(wants["args"]))
                print("number: ", call["id"])


def new_session() -> None:
    address = f"{SERVER}/apps/front_desk/users/leo/sessions/today"
    httpx.delete(address)
    httpx.post(address, json={}).raise_for_status()


match sys.argv[1:]:
    case ["ask", question]:
        new_session()
        show(send({"text": question}))
    case ["yes" | "no" as word, number]:
        show(send({"function_response": {"name": "adk_request_confirmation", "id": number,
                                         "response": {"confirmed": word == "yes"}}}))
    case _:
        print('python -m scripts.yes_from_far ask "..."   or   python -m scripts.yes_from_far yes NUMBER')
