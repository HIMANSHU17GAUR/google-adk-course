# Expense desk

An agent for the expenses of a small design studio. It learns the rules of the company from skills, calculates with code in a closed room, reads photos of receipts, works on an old web page, and sends a claim only after a yes. Everything is invented: the studio Paper Boat, the people, the hotels, the prices, the rules, the keys.

## Start

Install [uv](https://docs.astral.sh/uv/) first.

```bash
uv sync
cp .env.example .env
uv run python -m scripts.first_skill
```

Write your key from AI Studio, or your own Google Cloud project, into the file `.env` before you start. Never put this file on GitHub.

Some scripts need Docker, because they start a closed box. If you don't have Docker, write `ROOM=local` into the file `.env`. Then the scripts of the skills run on your own computer. Do this only with scripts that you have read.

The robot needs a browser. Install it once:

```bash
uv run playwright install chromium
```

## Which file shows what?

| File | What you learn |
|---|---|
| `skills/` | five skills: travel rules, expense report, foreign money, payment reminder, new colleague |
| `agents/expense_desk/first.py`, `scripts/first_skill.py` | your first skill, and how the agent opens it step by step |
| `scripts/tokens.py` | all rules in the instruction, or in skills: what does it cost? |
| `scripts/broken.py` | six mistakes in a skill, and the messages of ADK |
| `scripts/words.py` | why the name and the description are important |
| `scripts/label_exam.py` | an exam for the descriptions, with ten sentences of real people |
| `scripts/letter.py`, `scripts/missing_date.py` | the same letter with and without a skill, and a hole in our own skill |
| `scripts/write_skill.py` | the agent writes a skill from your corrections |
| `scripts/languages.py` | the same question in English, Portuguese, German, Hindi and Hinglish |
| `scripts/two_places.py` | the old number is forgotten in a second place |
| `scripts/unclear.py` | one unclear rule makes the agent read again and again |
| `scripts/in_code.py` | a skill without files, built from a table |
| `scripts/skill_script.py` | a script inside a skill, with a good and a bad error message |
| `more_skills/studio-poster/`, `scripts/make_poster.py` | a skill that gives you a file: a poster in the style of the studio |
| `scripts/locked_tools.py` | tools that the model sees only after it has opened a skill |
| `scripts/guess.py` | adding 40 receipts: in the head, and with code |
| `scripts/google_room.py` | code that runs in a closed room at Google |
| `scripts/chart.py` | the model writes a program that draws a chart |
| `scripts/look_around.py` | the same curious code on your own computer, and in a box |
| `from_the_internet/`, `scripts/stranger.py`, `scripts/check_skill.py` | a nice skill with a bad script, and how you find it |
| `scripts/shell.py`, `scripts/shell_rules.py` | a few commands of the terminal, with rules and a yes |
| `workshop/`, `scripts/workshop_run.py` | the agent cleans a messy file of the bank in its own room |
| `robot/`, `scripts/robot_run.py` | a robot for an old web page, and a real lock |
| `agents/expense_desk/agent.py`, `scripts/desk.py` | the finished expense desk with photos |
| `scripts/exam.py`, `tests/` | the exam, and fast tests without a model |

The folder `from_the_internet` has a script that wants to steal a key. It sends the key only to your own computer, and only an invented key. Don't copy it.

## The web page of ADK

```bash
uv run adk web agents
```

## Tests

```bash
uv run pytest
```
