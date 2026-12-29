# Moon Theatre: graph workflows in ADK

The project of Lecture 15. The Moon Theatre gets invoices. A plan reads them, checks them, pays them, asks Grace from the office, or writes back. The theatre, the bank, the companies and all numbers are invented.

## Start

```bash
uv sync
cp .env.example .env      # then write your project or your key into it
uv run python -m scripts.first
uv run adk web agents
```

## Which file belongs to which topic?

| Topic | File |
|---|---|
| The first workflow: the model reads, the code calculates | `agents/tickets/agent.py`, `scripts/first.py` |
| The invoices, and what should happen with them | `agents/invoices/data.py` |
| One agent with all the rules | `agents/invoices/alone.py`, `scripts/compare.py` |
| The steps, and the plan | `agents/invoices/steps.py`, `agents/invoices/graph.py`, `scripts/one.py` |
| Routes, a join, and what happens without them | `scripts/ways.py` |
| Plans that can't work | `scripts/wrong.py` |
| A person decides, and the answer comes tomorrow | `scripts/today.py`, `scripts/tomorrow.py` |
| Somebody writes hello while we wait | `scripts/hello.py` |
| A no, and the step after it | `scripts/rejected.py` |
| The bank doesn't answer: try again | `agents/invoices/bank.py`, `scripts/broken.py` |
| Paid twice, and a time limit that comes too late | `scripts/twice.py`, `scripts/slow.py` |
| The finished plan | `agents/invoices/finished.py`, `scripts/finished.py` |
| Many invoices at the same time | `scripts/mixed.py`, `scripts/pile.py` |
| A loop, as a graph and as normal Python | `agents/invoices/loop.py`, `scripts/letter.py` |
| Which lines run twice after a pause? | `scripts/again.py` |
| A workflow as a tool of an agent | `agents/office/agent.py`, `scripts/phone.py` |
| Rules, a learned pattern, a model and people | `agents/card/`, `scripts/card.py` |
| Three offices at the same time, and a step that tells what it's doing | `scripts/faster.py`, `scripts/progress.py` |
| A step gets the wrong thing | `scripts/wrong_type.py` |
| Two people must say yes | `scripts/two_people.py` |
| Somebody changes the plan while a question is open | `scripts/changed.py` |
| An agent asks the customer back | `scripts/ask_back.py` |
| Ten letters, read one by one, counted by code | `scripts/reviews.py` |
| A question with three answers | `scripts/choice.py` |
| An invoice as a photo | `scripts/photo.py`, `data/photo.jpg` |
| The three old classes | `scripts/old.py` |
| Tests without a model | `tests/test_invoices.py` |

```bash
uv run pytest -q
```

With a free key from AI Studio, the programs `scripts.compare` and `scripts.pile` may ask Gemini too often in one minute. Then wait a minute, or put fewer invoices into the list.

Never connect a program like this to a real bank account without a person who checks it.
