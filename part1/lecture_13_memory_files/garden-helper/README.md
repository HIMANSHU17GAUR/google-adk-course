# Garden helper

An agent for the customers of a small garden shop. It knows in October what a customer has said in March, it keeps photos and plans in a drawer, and it can forget a customer completely. Everything is invented: the shop Green Corner, the people, the prices. The three photos in `data/photos` are made by an AI.

The list of plants is an example for this lesson. It isn't advice for real pets. Ask a vet.

## Start

Install [uv](https://docs.astral.sh/uv/) first.

```bash
uv sync
cp .env.example .env
uv run python -m scripts.without
```

Write your key from AI Studio, or your own Google Cloud project, into the file `.env` before you start. Never put this file on GitHub.

## Which file shows what?

| File | What you learn |
|---|---|
| `scripts/without.py` | an agent without a memory, and a dog in danger |
| `scripts/season.py` | the three conversations of Nora in spring, used by the other programs |
| `scripts/words.py` | which word finds the dog? |
| `scripts/two_ways.py` | `load_memory` or `preload_memory`: five runs each |
| `scripts/file_memory.py` | a memory in a file. Start it twice |
| `agents/garden_helper/notebook.py` | our own memory service: short facts, with a date, and a search by meaning |
| `scripts/facts.py`, `scripts/notebook_exam.py` | the notebook, and an exam for its rules |
| `scripts/few.py` | all facts, or only the three best ones? |
| `scripts/moved.py` | Nora has moved: old facts and new facts |
| `scripts/never.py` | what must never be written down |
| `scripts/poison.py` | somebody tells lies |
| `scripts/about_me.py`, `agents/garden_helper/notes.py` | see, delete, and a button for private things |
| `scripts/when.py` | when do we write into the notebook? |
| `scripts/plan.py`, `agents/garden_helper/planner.py` | the agent draws a plan, with versions |
| `scripts/drawers.py` | who can see which file? No model |
| `scripts/photo.py` | three photos: in the conversation, or in the drawer |
| `scripts/tool_order.py` | the photo that never arrives: why the order of the tools matters |
| `scripts/papers.py` | PDF, Word, Excel and CSV |
| `scripts/price_list.py` | a tool with 2,000 lines |
| `scripts/long_talk.py`, `scripts/summer.py` | a whole summer in one conversation, five ways, and an exam |
| `scripts/look_summary.py` | what does a summary look like? |
| `scripts/new_month.py` | a new conversation each month |
| `scripts/cache.py` | what stops the cache? |
| `agents/garden_helper/shop.py`, `scripts/year.py` | the finished helper, and one year in one minute |
| `tests/` | fast tests without a model |

Some of these programs ask the model many times. `long_talk` sends more than 200 requests, and `poison` 80. Start with the others, if you have a free key.

## The web page of ADK

```bash
uv run adk web agents --memory_service_uri=notebook://notes.db
```

The file `agents/services.py` explains the word `notebook` to ADK.

## Tests

```bash
uv run pytest
```
