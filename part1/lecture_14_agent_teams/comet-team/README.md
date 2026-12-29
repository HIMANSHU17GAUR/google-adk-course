# Comet team

A help desk for a small internet company. One front desk, and several specialists: bills, technical help, contracts, passwords, and moving to a new home. The project shows when a team is better than one agent, and when it isn't. Everything is invented: the company Comet, the customers, the invoices, the prices.

## Start

Install [uv](https://docs.astral.sh/uv/) first.

```bash
uv sync
cp .env.example .env
uv run python -m scripts.first
```

Write your key from AI Studio, or your own Google Cloud project, into the file `.env` before you start. Never put this file on GitHub.

## Which file shows what?

| File | What you learn |
|---|---|
| `scripts/first.py` | a front desk and four specialists. Who answers? |
| `scripts/letters.py front_desk` | what ADK adds to the letter, and what a specialist sees |
| `scripts/who_next.py` | who gets the next message? Three settings |
| `scripts/routing.py` | twenty real messages, short and good descriptions |
| `scripts/fifth.py` | a fifth specialist, and who loses customers because of its sign |
| `scripts/book.py` | the visitor book: visitors, requests and tokens for each desk |
| `scripts/nobody.py` | messages that belong to nobody |
| `scripts/circle.py` | two departments send a customer around |
| `scripts/alone.py`, `scripts/price.py` | one agent with all tools, or the team? |
| `scripts/trick.py` | tricks at the wrong desk: why rights must be separated |
| `scripts/promise.py` | an agent promises something that it can't do |
| `scripts/as_tool.py guess`, `scripts/as_tool.py measure` | one agent asks another one: five ways |
| `scripts/moving.py` | the modes chat, task and single_turn |
| `scripts/one_by_one.py`, `scripts/at_once.py`, `scripts/critic.py code` | one after the other, at the same time, in a loop |
| `scripts/in_code.py` | our own code decides who gets the message |
| `scripts/consult.py 1 2 3` | a small model asks a strong one |
| `scripts/person.py`, `scripts/person.py rule` | when should a person take over? |
| `scripts/exam.py` | first each specialist alone, then the whole team |
| `scripts/one_day.py` | the finished team, one day with one customer |
| `agents/comet` | the agents. The finished team is in `finished.py` |

## Try the finished team in the web page of ADK

```bash
uv run adk web agents
```

## Fast tests, without a model

```bash
uv run pytest -q
```

This is Lecture 14 of the course "Google ADK: from zero to production AI agents" on the YouTube channel Cloud Tech.
