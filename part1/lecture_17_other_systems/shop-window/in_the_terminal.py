"""The same screen, but in the terminal: uv run python in_the_terminal.py "A lamp for my kitchen?" """

import asyncio
import json
import sys

from dotenv import load_dotenv

load_dotenv()

from screens import ask  # noqa: E402  (after .env)


def draw(parts: list[dict]):
    by_id = {part["id"]: part for part in parts}

    def lines(part: dict) -> list[str]:
        kind = part["component"]
        if kind == "Lamp":
            return ["   /\\   ", "  /__\\  ", "   ||   ", "   ==   ", part["color"]]
        if kind == "Text":
            return [part["text"].upper() if part.get("big") else part["text"]]
        if kind == "Button":
            return [f"[ {part['text']} ]"]
        blocks = [lines(by_id[child]) for child in part["children"]]
        if kind == "Card":
            return [line.center(26) for block in blocks for line in block]
        height = max(map(len, blocks))                                  # Row: next to each other
        return [" | ".join((block + [""] * height)[i].center(26) for block in blocks) for i in range(height)]

    print("\n".join(lines(by_id["root"])))


async def main():
    answer = await ask(" ".join(sys.argv[1:]) or "I need a lamp for a child's room. It loves the sea.")
    print(json.dumps(answer["parts"][:3], indent=1), "...\n")
    print(answer["text"], "\n")
    if answer["parts"]:
        draw(answer["parts"])


asyncio.run(main())
