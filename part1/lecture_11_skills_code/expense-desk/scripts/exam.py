"""The exam: questions with known answers, and the whole trip to Vienna. Each part runs three times."""

import asyncio
from pathlib import Path

from google.genai import types

from agents.expense_desk.agent import root_agent
from scripts.helper import Chat

QUESTIONS = [  # the question, and words that have to be in the answer
    ("Do I get money for a taxi at 11 in the evening, 35 euros?", ["yes", "40"]),
    ("My hotel in Zurich costs 180 euros a night. Is that fine?", ["170"]),
    ("I lost a receipt for 60 euros, and there is no copy. What now?", ["50"]),
    ("How many euros are 250 British pounds from January 2027?", ["290"]),
    ("I drove 210 kilometres with my own car. How much do I get?", ["63"]),
    ("Can I get my new running shoes paid?", ["nora"]),
]


async def question(text: str, words: list[str]) -> bool:
    answer = (await Chat(root_agent).say(text)).text.lower()
    return all(word in answer for word in words)


async def trip() -> str:
    photos = [types.Part.from_bytes(data=file.read_bytes(), mime_type="image/png")
              for file in sorted(Path("receipts/vienna").glob("*.png"))]
    chat = Chat(root_agent)
    await chat.say("I'm back from Vienna. Here are my receipts.", *photos)
    session = await chat.runner.session_service.get_session(app_name="paper_boat", user_id=chat.user,
                                                            session_id=chat.session.id)
    return session.state.get("draft", {}).get("total_back", "no draft")


async def main():
    for text, words in QUESTIONS:
        marks = await asyncio.gather(*(question(text, words) for _ in range(3)))
        print(f"{sum(marks)} of 3   {text}")
    print("the trip, right is 617.40:", *[await trip() for _ in range(3)])


if __name__ == "__main__":
    asyncio.run(main())
