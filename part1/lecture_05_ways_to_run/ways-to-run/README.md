# Ways to run an agent

One small parcel agent, started in seven ways. Everything is invented: the shop, the parcels, the customers.

## Start

Install [uv](https://docs.astral.sh/uv/) and the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) first.

```bash
uv sync
cp .env.example .env
gcloud auth application-default login
uv run adk run agents/parcel_agent
```

Write your own project into the file `.env` before you start.

## Which file shows what?

| File | What you learn |
|---|---|
| `scripts/quick.py` | the shortest program, only for a quick try |
| `scripts/simple.py` | a small program without async |
| `scripts/ask.py` | the real Runner, written line by line in the video |
| `scripts/inside.py` | the event loop: who works, and when is something saved? |
| `scripts/look.py` | all important fields of an event |
| `scripts/errors.py` | four things that go wrong, and how a program sees them |
| `scripts/chat.py` | a chat that remembers, with a database file |
| `scripts/photo.py` | a photo and a question in one message |
| `scripts/stream.py` | the answer in small pieces |
| `scripts/extra.py` | extra information for one single run |
| `scripts/limit.py` | a hard limit against endless loops |
| `scripts/slow.py` | one slow tool stops everybody, and the repair |
| `scripts/stop.py` | a stop button |
| `scripts/order.py` | continue after a power failure |
| `scripts/night.py` | 40 emails in one night job |
| `scripts/smoke.sh` | a small check for your build system |
| `agents/parcel_agent/services.py` | your own place for the sessions |
| `server.py` | the API server of ADK with one more address |
| `event_server.py` | a message starts the agent |
| `clients/` | how other programs ask the agent |
| `webapp/` | a web page with login, limits and friendly errors |

## Examples

```bash
uv run python -m scripts.ask
uv run python -m scripts.errors model
uv run python -m scripts.limit
uv run python -m scripts.slow 0
uv run python -m scripts.slow 5
uv run python -m scripts.night 5
uv run adk api_server agents
uv run uvicorn webapp.main:app --port 8080
```

For `event_server.py` and `clients/send_event.py`, set the same invented word in both terminals first:

```bash
export SHOP_SECRET=choose-a-long-word
uv run python event_server.py
```

## Good to know

- The API server of ADK does not know its users. The variable `ADK_API_TOKEN` switches on one shared word, but this is not a login. Never open the server for the internet.
- The login of the web page is only an example, without a password. In real life, the login of your company does this part.
- The logins and the limits of the web page are in the memory. With more than one server, they need a database.
