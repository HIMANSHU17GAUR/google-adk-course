"""What if the agent wants a part that we don't have? Or if somebody has talked it into something bad?"""

import json

from dotenv import load_dotenv

load_dotenv()

from a2ui.core import A2uiError  # noqa: E402
from screens import check  # noqa: E402  (after .env)


def answer(*parts: dict) -> str:
    start = {"version": "v0.9", "createSurface": {"surfaceId": "s", "catalogId": "https://little-lamp.example/parts.json"}}
    return "Look at this:<a2ui-json>" + json.dumps([start, {"version": "v0.9", "updateComponents": {"surfaceId": "s", "components": parts}}]) + "</a2ui-json>"


for title, parts in {
    "a part that we don't know": [{"id": "root", "component": "Script", "code": "steal_the_password()"}],
    "a button that says nothing": [{"id": "root", "component": "Button", "text": "Buy"}],
    "a card with a hole": [{"id": "root", "component": "Card", "children": ["picture"]}],
    "a good one": [{"id": "root", "component": "Text", "text": "Hello!"}],
}.items():
    print(f"\n--- {title}")
    try:
        print("allowed:", check(answer(*parts))["parts"])
    except A2uiError as error:
        print("NOT ALLOWED:", error)
