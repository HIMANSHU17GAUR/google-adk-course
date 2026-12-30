# Little Lamp and Red Fox: agents of two companies

Video: [Agents that work with other systems](https://youtu.be/DaRw0MUXa0g)

The project of Lecture 17. A small lamp shop asks the agent of a parcel company. All shops, people, numbers and keys are invented.

| Folder | What it is |
|---|---|
| `red-fox/` | the parcel company. Its agent has a door for other agents |
| `lamp-shop/` | the shop. Its agent asks Red Fox |
| `customs-office/` | an agent in JavaScript, without ADK and without a model |
| `shop-window/` | the web page of the shop: AG-UI and A2UI |
| `carriers/` | three more parcel companies, without a model. Only for the three offers |

Each folder is its own project, because in real life, each company has its own computer. You need `uv`, and Node.js only for the customs office.

## Start

Do this once in `red-fox`, `lamp-shop`, `shop-window` and `carriers` (`carriers` needs no `.env`):

```bash
uv sync
cp .env.example .env      # then write your project or your key into it
```

Terminal 1, in `red-fox`:

```bash
uv run uvicorn server:app --port 8001
```

Terminal 2, in `lamp-shop`:

```bash
uv run python -m scripts.ask "Hello! Where is my lamp? Order 1001."
uv run adk web agents
```

## Which file belongs to which topic?

| Topic | File |
|---|---|
| The agent of Red Fox, and its door | `red-fox/agents/red_fox/`, `red-fox/server.py` |
| The shop asks Red Fox | `lamp-shop/agents/lamp_shop/agent.py` |
| What does the answer look like without an agent? | `lamp-shop/scripts/raw.py` |
| Red Fox only sends words | `red-fox/server_quiet.py` |
| What leaves our shop? Three ways | `lamp-shop/scripts/wire.py` |
| Good and bad descriptions | `lamp-shop/scripts/follow_up.py` |
| Red Fox doesn't answer, or too late | `lamp-shop/scripts/trouble.py` |
| A door with a key | `red-fox/server_key.py` with port 8003, then `scripts.trouble no_key key` |
| Red Fox was hacked | `red-fox/server_hacked.py` instead of `server.py`, then `lamp-shop/scripts/hacked.py` |
| Red Fox asks back, and we say yes | `lamp-shop/scripts/yes_please.py`, `lamp-shop/scripts/send_back.py` |
| Another language, no model | `customs-office/server.mjs`, `lamp-shop/scripts/customs.py` |
| The agent as an MCP server, or only one tool | `red-fox/mcp_server.py`, `red-fox/mcp_tools.py`, `lamp-shop/scripts/as_a_tool.py` |
| A phone book for agents | `lamp-shop/phone_book.json`, `lamp-shop/scripts/phone_book.py` |
| Three offers at the same time, or one after the other | `carriers/three_companies.py`, then `lamp-shop/scripts/offers.py` |
| How long does a call to another agent take? | `lamp-shop/scripts/how_fast.py` |
| News wakes up an agent | `lamp-shop/news_server.py`, `lamp-shop/agents/parcel_news/`, `lamp-shop/scripts/news.py` |
| No letter twice | `lamp-shop/agents/parcel_news_once/agent.py` |
| The agent uses the web page (AG-UI) | `shop-window/server.py`, `shop-window/page.html` |
| The agent designs the screen (A2UI) | `shop-window/agents/lamp_cards/`, `shop-window/screens.py`, `shop-window/cards.html` |
| The same screen in the terminal | `shop-window/in_the_terminal.py` |
| Screens that are not allowed | `shop-window/bad_screens.py` |

The door with the key needs its own port, also in the card: `PORT=8003 uv run uvicorn server_key:app --port 8003`

The web page: `uv run uvicorn server:app --port 8020` in `shop-window`, then open `http://localhost:8020` and `http://localhost:8020/cards`.

Tests without a model: `uv run pytest -q` in `lamp-shop`.

The keys in this project are only examples. In real life, a key comes from a safe place like Secret Manager, and never from the code.
