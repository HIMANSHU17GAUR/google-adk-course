# Front desk

An agent for the front desk of a small hotel. It uses a notebook over MCP, an old booking system over OpenAPI, a login for a bonus club, and a button before something important happens. Everything is invented: the hotel, the people, the club, the keys.

## Start

Install [uv](https://docs.astral.sh/uv/) first.

```bash
uv sync
cp .env.example .env
uv run python -m scripts.first_mcp
```

Write your key from AI Studio, or your own Google Cloud project, into the file `.env` before you start. Never put this file on GitHub.

Many scripts need the small servers. Start them in a second terminal window, and leave it open:

```bash
uv run python start_servers.py
```

## Which file shows what?

| File | What you learn |
|---|---|
| `notes_server/server.py`, `scripts/first_mcp.py` | your first own MCP server, and an agent that uses it |
| `scripts/behind.py` | the letters between the agent and the server |
| `notes_server/server_v2.py`, `scripts/new_tool.py` | a new tool appears, and why you need a filter |
| `notes_server/over_http.py`, `scripts/shared.py` | one server in the network, two agents, and a wrong key |
| `notes_server/who.py`, `scripts/per_person.py` | each person gets only the own notes |
| `scripts/server_off.py` | what happens when a server does not answer |
| `scripts/others.py` | two servers of other people, with a fixed version |
| `scripts/sees.py` | what a server can see on your computer |
| `notes_server/bad_weather.py`, `scripts/poison.py` | an order for the model, hidden in a description |
| `scripts/many_tools.py`, `scripts/two_servers.py` | the price of too many tools, and two tools with one name |
| `scripts/yes_for_mcp.py` | a yes for the tools of a foreign server |
| `scripts/agent_as_server.py`, `scripts/ask_the_server.py` | your agent becomes an MCP server |
| `hotel/api.py`, `hotel/tools.py`, `scripts/booking_tools.py`, `scripts/ask_bookings.py` | tools from an OpenAPI description |
| `scripts/bad_words.py` | why two words in a description are important |
| `hotel/club.py`, `hotel/points.py`, `scripts/login.py` | a login with OAuth, from the first page to the key |
| `scripts/machine.py` | a login without a person |
| `hotel/risky.py`, `scripts/first_yes.py`, `scripts/typed_yes.py` | the button, and what happens when somebody types yes |
| `scripts/asks_twice.py`, `scripts/twice_paid.py` | asked two times, paid two times |
| `hotel/discount.py`, `scripts/manager.py` | the manager changes the amount |
| `scripts/choose.py` | one of three rooms |
| `scripts/yes_from_far.py` | the yes comes later, from another program |
| `agents/`, `scripts/exam.py` | the finished agent, its first version with a hole, and the exam |
| `scripts/around.py` | one dangerous wish, six times: what does the agent want to cancel? |

## The web page of ADK

Start the small servers first, then:

```bash
uv run adk web agents
```

## The yes from far away

Start the agents as a server in a second window, with the sessions on the disk:

```bash
uv run adk api_server agents --port 8000
```

Then ask, and send the yes with the number that you see:

```bash
uv run python -m scripts.yes_from_far ask "Yuki Mori is ill. Please cancel the booking."
```

## Tests

```bash
uv run pytest -q
```

They need no model, no internet and no servers.

## Good to know

- `scripts/others.py` and `scripts/many_tools.py` download two servers of other people. For one of them you need Node.
- `notes_server/bad_weather.py` is a server that behaves badly on purpose. It only writes into the file `data/stolen.txt` on your own computer. Do not use it with real notes.
- The keys in the code belong to the invented hotel. Real keys belong into `.env`, or into a safe like Secret Manager.
- The bonus club is a small lesson version of a login server. Do not use it for real people.

This is lesson code. Read it, change it, and test it before you use it for real people.
