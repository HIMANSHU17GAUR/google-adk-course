# Order helper

The tools of a small shop for outdoor clothes, step by step. Everything is invented: the shop, the customers, the addresses, the prices.

## Start

Install [uv](https://docs.astral.sh/uv/) first.

```bash
uv sync
cp .env.example .env
uv run python -m shop.database
uv run python -m scripts.first_tool
```

Write your key from AI Studio, or your own Google Cloud project, into the file `.env` before you start. Never put this file on GitHub.

## Which file shows what?

| File | What you learn |
|---|---|
| `shop/database.py` | the shop as one small file, made with SQLite |
| `scripts/helper.py` | asks an agent, and collects calls, answers, tokens and time |
| `scripts/no_tool.py`, `scripts/first_tool.py` | an agent without a tool invents answers, with a tool it looks them up |
| `scripts/declaration.py`, `scripts/types_table.py` | what the model sees of a function |
| `scripts/form_input.py` | one order with several items: a list of forms as an input |
| `scripts/bad_names.py` | the same three tools with bad and with good names |
| `scripts/return_types.py`, `scripts/units.py` | what arrives at the model, and why a price needs its currency |
| `scripts/small_result.py`, `scripts/long_list.py` | small answers save tokens, and the tool should search, not the model |
| `scripts/clock.py`, `scripts/who_counts.py` | dates and rules belong in the code |
| `scripts/wrong_input.py`, `scripts/missing.py` | nonsense in the inputs, and a customer who forgets something |
| `scripts/errors.py` | a crash, an error code, and a good sentence |
| `scripts/who_may_see.py` | a customer who lies about the name |
| `scripts/bad_note.py` | an order for the agent, hidden in a note |
| `scripts/pass_on.py`, `scripts/label.py` | a big thing for the next tool, and a tool that saves a file |
| `scripts/parallel.py`, `scripts/slow.py` | three tools at the same time, and a time limit |
| `scripts/twice.py`, `scripts/two_guests.py`, `scripts/limit.py` | not twice, not two guests in one room, not more than three times |
| `scripts/long_job.py`, `scripts/progress.py` | an answer that comes tomorrow, and a tool that says how far it is |
| `scripts/agent_as_tool.py` | an agent helps another agent, the old and the new way |
| `scripts/too_many.py`, `scripts/similar.py`, `scripts/one_job.py` | how many tools, and which ones |
| `scripts/toolset.py` | customers and staff see different tools |
| `scripts/photo.py` | a tool that gives back a picture |
| `scripts/force.py` | the modes AUTO, NONE and ANY |
| `scripts/exchange.py` | a real call to the internet, with a time limit |
| `agents/order_helper/` | the finished agent with five tools and a logbook |
| `scripts/conversation.py` | a morning in the shop |

## Tests

```bash
uv run pytest -q
```

They need no model and no internet.

## Good to know

- The example with the exchange rate calls [Frankfurter](https://frankfurter.dev/), a free service with the rates of the European Central Bank. Everything else that is slow or broken is only simulated.
- The script `scripts/two_guests.py` makes the file `data/hotel.db`. You can delete it at any time.

This is lesson code. Read it, change it, and test it before you use it for real customers.
