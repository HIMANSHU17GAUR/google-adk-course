# Connect any model

One help desk for rented coffee machines, and many different models. Everything is invented: the company, the machines, the customers.

## Start

Install [uv](https://docs.astral.sh/uv/) and the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) first.

```bash
uv sync
cp .env.example .env
gcloud auth application-default login
uv run python -m scripts.many
```

Write your own project into the file `.env` before you start. With a key from AI Studio, only the examples with Gemini work. The open models in this project come from Google Cloud.

## Which file shows what?

| File | What you learn |
|---|---|
| `agents/help_desk/agent.py` | the agent: one tool, one form, six possible decisions |
| `scripts/helper.py` | asks an agent, and measures time, tokens and tools |
| `scripts/raw.py` | a model without any agent |
| `scripts/names.py` | which class ADK takes for which name |
| `scripts/settings.py` | the model as an object: retries, location, version |
| `scripts/where.py` | which model answers in which location |
| `scripts/first_word.py` | how long until the first word, and until the end |
| `scripts/mirror.py` | what ADK really sends, for Gemini and for the others |
| `scripts/many.py` | one ticket, eight models |
| `scripts/models.py`, `scripts/repair.py` | two models forget the tool, and the repair |
| `scripts/exam.py`, `scripts/price.py` | twelve tickets with right answers, and what a month costs |
| `scripts/style.py` | the same rules for six models |
| `scripts/eyes.py`, `scripts/search.py` | what does not work with every model |
| `scripts/claude.py`, `scripts/keys.py` | models from other companies, and the errors without access |
| `scripts/switch.py`, `scripts/team.py` | another model in the middle of a conversation, two models in a team |
| `scripts/local.py`, `scripts/compat.py` | a model on your own computer |
| `scripts/effort.py` | how long may an open model think? |
| `scripts/broken_server.py`, `scripts/fallback.py`, `scripts/polite.py` | the bad days: retry, second model, friendly sentence |
| `scripts/silent.py` | the first model never answers, and nobody notices it |
| `scripts/router.py`, `scripts/consult.py` | easy to the small model, difficult to the big one |
| `scripts/fake.py` | a model for tests, without the internet |
| `scripts/sort.py` | a decision with a probability |
| `scripts/later.py` | work that can wait costs less |
| `scripts/outside.py`, `scripts/shadow.py` | the model name from outside, and a new model in the shadow |

## The bad day

```bash
uv run python -m scripts.broken_server &
uv run python -m scripts.fallback
uv run python -m scripts.polite
kill %1
```

## A model on your own computer

Install [Ollama](https://ollama.com/download), then:

```bash
ollama pull gemma4:e2b-it-q4_K_M
uv run python -m scripts.local gemma4:e2b-it-q4_K_M
uv run python -m scripts.compat
```

## Prices

The prices in `scripts/exam.py` are from 26 December 2026. Look at the [price page of Google](https://cloud.google.com/gemini-enterprise-agent-platform/generative-ai/pricing) before you calculate with them.

This is lesson code. Read it, change it, and test it before you use it for real customers.
