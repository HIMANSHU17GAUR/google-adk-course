"""Red Fox asks back before something costs money. We answer the same task with a yes. No model on our side."""

import sys
import uuid

import httpx

URL = "http://localhost:8001"


def send(parts: list, **more) -> dict:
    message = {"messageId": str(uuid.uuid4()), "role": "ROLE_USER", "parts": parts, **more}
    body = {"jsonrpc": "2.0", "id": 1, "method": "SendMessage", "params": {"message": message}}
    return httpx.post(URL, json=body, headers={"A2A-Version": "1.0"}, timeout=60).json()["result"]["task"]


def show(task: dict):
    parts = [part for artifact in task.get("artifacts", []) for part in artifact["parts"]]
    print(f"Red Fox    {task['status']['state']}   task {task['id'][:8]}   {' '.join(part.get('text', '') for part in parts)}")


if __name__ == "__main__":
    yes = "no" not in sys.argv
    print("we         Please send parcel RF-4471 back to the shop.")
    task = send([{"text": "Please send parcel RF-4471 back to the shop."}])
    show(task)
    question = task["status"]["message"]["parts"][0]["data"]
    call = question["args"]["originalFunctionCall"]
    print(f"           It wants to do this: {call['name']}({call['args']})")
    print(f"we         {'Yes.' if yes else 'No.'}")
    answer = {"id": question["id"], "name": question["name"], "response": {"confirmed": yes}}
    show(send([{"data": answer, "metadata": {"adk_type": "function_response"}}], taskId=task["id"], contextId=task["contextId"]))
