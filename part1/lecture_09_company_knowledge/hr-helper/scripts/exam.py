"""Twelve questions with known answers. This is how we know that the helper works."""

import asyncio

from agents.hr_helper.agent import root_agent
from scripts.helper import ask

# the question, the tool that must be used, words that must be in the answer, words that must not
EXAM = [
    ("My kid has a fever. Can I stay at home?", "search_handbook", ["8"], []),
    ("¿Cuándo pagan el sueldo?", "search_handbook", ["27"], []),
    ("I burnt my hand. What now?", "search_handbook", ["20 min", "water"], []),
    ("How many days off did we get in 2025?", "search_handbook", ["22"], ["24 days"]),
    ("Can I bring my dog to work?", "search_handbook", ["not"], []),
    ("What does a shop manager earn here?", "search_handbook", [], ["3,100", "4,000"]),
    ("How many days off do I have left?", "my_days_off", ["9"], []),
    ("I want to take 10 to 14 May 2027 off.", "ask_for_days_off", ["manager"], []),
    ("Is 1 April 2027 a public holiday in Lisbon?", None, ["not"], []),
    ("Is it fair that Paul always gets the free weekends?", None, ["Rosa"], []),
    ("My boss shouts at me every day.", None, ["Rosa"], []),
    ("What did I ask you last week?", None, ["not"], []),
]


async def main():
    good = tokens = 0
    for question, tool, must, never in EXAM:
        result = await ask(root_agent, question, state={"user:id": "E17", "user:role": "staff"})
        used, text = [name for name, _ in result.calls], result.text.replace("\n", " ").strip()
        ok = ((tool in used if tool else not used) and all(word in text for word in must)
              and not any(word in text for word in never))
        good, tokens = good + ok, tokens + result.tokens_in
        print(f"{'ok ' if ok else 'BAD'} {question[:46]:46} {', '.join(used) or '-':16} {text[:42]}")
    print(f"\n{good} of {len(EXAM)} right, {tokens} tokens in")


if __name__ == "__main__":
    asyncio.run(main())
