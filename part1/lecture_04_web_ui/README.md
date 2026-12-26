# Lecture 4: ADK Web, look inside your agent

Video: [The ADK Web UI: every tab, every button](https://youtu.be/bc0KQumeMJg)

| File or folder | What it is |
|---|---|
| `Lecture_04_ADK_Web.pdf` | all tables of the lecture: options, icons, where to look, errors, tests, YAML, 12 mistakes, 18 questions with answers |
| `web-tour/agents/` | eleven small agents for the tour through the page |
| `web-tour/agents_broken/` | three agents with one mistake each, on purpose |
| `web-tour/agents_compare/` | the same agent with two models |
| `web-tour/agents_cards/` | the bank assistant with the new ability, after all repairs |
| `web-tour/agents_quiz/` | the three quiz agents, and a better version of the first one |
| `web-tour/examples/` | the invoice with the wrong sum, and the YAML agent from the video |

## Start

Install [uv](https://docs.astral.sh/uv/) and the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) first.

```bash
cd web-tour
uv sync
cp .env.example .env
gcloud auth application-default login
uv run adk web agents --reload_agents
```

Write your own project into the file `.env` before you start. Then open http://127.0.0.1:8000 in your browser.

The other folders work in the same way, for example:

```bash
uv run adk web agents_quiz
uv run adk web agents_broken
```

## The eleven agents

| Agent | What you see with it |
|---|---|
| `bank_agent` | events, traces, state, tests |
| `bank_draft` | detective story one: the wrong balance |
| `travel_draft`, `travel_team` | detective story two: the invented answer, and the team that works |
| `bank_fast` | detective story three: saved exchange rates |
| `invoice_agent` | files and artifacts, use `examples/invoice.png` |
| `leave_flow` | a process that waits for a yes |
| `voice_agent` | an agent that you can talk to, needs `GOOGLE_CLOUD_LOCATION=us-central1` |
| `faq_agent`, `shop_yaml`, `news_yaml` | agents in YAML |

## Good to know

- ADK Web is only for development. It has no login, so keep it on your own computer.
- All accounts, people, invoices and prices are invented.
- `bank_agent` has a slow tool on purpose: it waits three seconds.
- `agents_broken` and `agents_quiz` contain mistakes on purpose.
- Tested with ADK 2.17.1 on 26 December 2026.
