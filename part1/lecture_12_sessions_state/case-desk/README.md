# Case desk

An agent for the customers of a small shop for outdoor clothes. It remembers a conversation, also after a restart, and it knows a customer who comes back. Everything is invented: the shop Blue Tent, the people, the orders, the card numbers.

## Start

Install [uv](https://docs.astral.sh/uv/) first.

```bash
uv sync
cp .env.example .env
uv run python -m scripts.inside
```

Write your key from AI Studio, or your own Google Cloud project, into the file `.env` before you start. Never put this file on GitHub.

## Three places for conversations

`scripts/talk.py` says one sentence, and then the program ends. Start it twice, and look what is left.

```bash
uv run python -m scripts.talk memory ana "I am Ana. The zip of my jacket is broken. Order 1042."
uv run python -m scripts.talk memory ana "What was the problem again?"
```

Then write `file` instead of `memory`, and then `database`. For the last one you need PostgreSQL. With Docker, this is one command:

```bash
docker run -d --rm --name cases-db -p 127.0.0.1:5433:5432 -e POSTGRES_USER=desk -e POSTGRES_PASSWORD=only-for-this-lesson -e POSTGRES_DB=cases postgres:17-alpine
```

It only listens to your own computer. Stop it with `docker stop cases-db`, then the database is gone, too.

## Which file shows what?

| File | What you learn |
|---|---|
| `agents/case_desk/agent.py` | the agent, its tools, and the yellow note |
| `scripts/inside.py` | one conversation, and then we open the folder |
| `scripts/listen.py` | what the runner wants from the session service, and when |
| `scripts/storage.py`, `scripts/talk.py` | memory, a file, a database |
| `scripts/prefixes.py` | four kinds of state: who can see what? No model |
| `scripts/one_answer.py` | `temp:`, a fact for one answer only |
| `scripts/returning.py` | Ana comes back, and the agent knows her name |
| `scripts/order_page.py` | the page knows the order, so the agent knows it, too |
| `scripts/poster.py` | one notice for all customers, and why the old letters are stronger |
| `scripts/wrong_way.py` | four ways to change the state from outside. One doesn't work |
| `scripts/inner.py`, `scripts/round_trip.py` | a change inside of a value, and what comes back from a file |
| `scripts/typo.py` | a typing mistake in a key, and a list of allowed keys |
| `scripts/big_state.py`, `scripts/growing.py` | what a full note and a long conversation cost |
| `scripts/thick.py` | a folder with 5,000 pages. No model |
| `scripts/which_session.py` | go on, or begin a new conversation? No model |
| `scripts/channels.py` | mail and group chat: choose the ID yourself |
| `scripts/double_click.py`, `scripts/two_servers.py` | two clicks at the same time, and two servers |
| `scripts/stranger.py`, `scripts/crowd.py` | a stranger with a number, and thirty customers |
| `scripts/form.py` | a form that waits, also after a restart |
| `scripts/colleague.py` | a human writes into the conversation |
| `scripts/sidebar.py` | the list of old chats, with titles |
| `scripts/evidence.py` | who has changed the case, and when? |
| `scripts/go_back.py` | rewind: one step back |
| `scripts/private.py`, `agents/case_desk/careful.py` | a card number in the chat |
| `scripts/forget_me.py` | please delete everything about me |
| `old/make_old_db.py` | a database in the form of last year |
| `agents/case_desk/desk.py`, `scripts/finished.py` | the finished desk |
| `tests/` | fast tests without a model |

## A database from an older ADK

```bash
uv run old/make_old_db.py
uv run adk migrate session --source_db_url=sqlite:///old/last_year.db --dest_db_url=sqlite:///old/new.db
```

## The web page of ADK

```bash
uv run adk web agents
```

It keeps the chats in the folder `.adk`. Another place: `--session_service_uri=sqlite:///web.db`

## Tests

```bash
uv run pytest
```
