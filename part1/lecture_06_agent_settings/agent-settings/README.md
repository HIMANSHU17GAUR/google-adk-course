# Every setting of an agent

One invoice checker for a small shop, built one setting at a time. Everything is invented: the shop, the suppliers, the invoices.

## Start

Install [uv](https://docs.astral.sh/uv/) and the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) first.

```bash
uv sync
cp .env.example .env
gcloud auth application-default login
uv run python -m scripts.one 01
```

Write your own project into the file `.env` before you start.

## Which file shows what?

| File | What you learn |
|---|---|
| `agents/invoice_agent/` | the complete agent: name, model, description, instruction, form |
| `agents/hole_checker/` | an agent that finds the holes in your instruction |
| `prompts/` | the same instruction in six steps, from weak to strong |
| `data/invoices/` | twelve documents: easy, German, in yen, wrong sum, a reminder, an advert |
| `scripts/names.py` | which names are allowed |
| `scripts/models.py` | which model an agent takes when you write none |
| `scripts/request.py` | what the model really reads |
| `scripts/routing.py` | bad and good descriptions in a team |
| `scripts/one.py` | the finished agent reads one document |
| `scripts/helper.py` | asks an agent, and gives back the answer |
| `scripts/prompt.py` | try one of the six instructions on one document |
| `scripts/holes.py` | let the hole checker read an instruction |
| `scripts/hotel.py` | from three stories to an agent for a hotel |
| `scripts/fewshot.py`, `scripts/conflict.py` | examples, and rules that fight |
| `scripts/dontknow.py`, `scripts/secret.py` | the rule for not knowing, and why secrets do not belong here |
| `scripts/language.py`, `scripts/style.py` | language of the user, one question back, three readers |
| `scripts/cv.py`, `scripts/sales.py`, `scripts/returns.py` | the same recipe for HR, sales and customer service |
| `scripts/state.py`, `scripts/braces.py` | placeholders and curly brackets |
| `scripts/branches.py` | one agent for forty branches |
| `scripts/round_trip.py` | the order of the callbacks |
| `scripts/rules_file.py` | rules in a saved file |
| `scripts/today.py`, `scripts/everywhere.py`, `scripts/static.py` | the date, one rule for all agents, the cache |
| `scripts/wrong_place.py`, `scripts/settings.py`, `scripts/thinking.py`, `scripts/thoughts.py` | settings for the model |
| `scripts/four_forms.py`, `scripts/descriptions.py`, `scripts/judgement.py`, `scripts/broken.py` | forms and their limits |
| `scripts/order_check.py`, `scripts/loop.py` | a tool and a form in one agent |
| `scripts/memory.py`, `scripts/as_tool.py`, `scripts/handover.py`, `scripts/talk_and_fill.py` | from one agent to the next |
| `scripts/score.py` | is the new instruction really better? |
| `scripts/pay_run.py` | the morning job: everything together |

## Examples

```bash
uv run python -m scripts.prompt 1_weak 05
uv run python -m scripts.prompt 6_example 05
uv run python -m scripts.returns
uv run python -m scripts.returns 5
uv run python -m scripts.pay_run
```

The answers of a model are never exactly the same. Your output can look a little different from the video.
