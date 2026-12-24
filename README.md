# Google ADK: from zero to production AI agents (course code)

Hands-on code for the free video course **"Google ADK: from zero to production AI agents"** on the YouTube channel **[Cloud Tech](https://www.youtube.com/@cloudtech2708)**.

## Start here: full hands-on videos

| Video | Code and guide | What you build |
|---|---|---|
| [Build & deploy a real AI agent](https://youtu.be/EyAF_1S5ntg) (32 min) | [`hands_on/incident-agent`](hands_on/incident-agent) | Three agents that find out why a service is broken and repair it after your approval. ADK Web, Agent Runtime, Gemini Enterprise |
| [One MCP server, two AI agents](https://youtu.be/w-QBnVrDY_8) (31 min) | [`hands_on/shared-toolbox`](hands_on/shared-toolbox) | One toolbox (MCP server) for two agents. Test it by hand, connect both agents, then repair one line that helps both. BigQuery, MCP Inspector, ADK Web |

## The course

The course starts from zero (no AI or coding background needed) and goes all the way to how senior architects design secure, reliable agents with Google's [Agent Development Kit (ADK)](https://google.github.io/adk-docs/).

**Part 1 (24 lessons, about 3.5 hours)** covers AI and LLM basics, then LLM agents with ADK: tools, sessions and state, structured output, memory, callbacks, agent teams, the limits of agents, and a complete help desk project.

**Part 2 (32 lessons, about 4.75 hours)** covers ADK workflows, from the first graph to production: Gemini 3 and Gemini 4 models, routing, parallel work, loops, nested and dynamic workflows, collaborative agents, retries, human approval, durable runs, event-driven agents, observability, testing, security, migration from ADK 1.x, deployment to Google Cloud, and a complete refund-system capstone. See [`part2/README.md`](part2/README.md).

**Part 3 (27 lessons, about 4 hours)** is about quality: unit tests for tools, a fake model, golden replays, eval sets and `adk eval`, trajectory metrics, AI judges and rubrics, grounding, cost, simulated customers, repeated runs, custom metrics, eval datasets, choosing a model, prompt optimization, quality gates in CI, logs, OpenTelemetry traces, Prometheus and Grafana, Cloud Logging and Cloud Trace, BigQuery agent analytics, nightly checks on real conversations, and a capstone quality gate. See [`part3/README.md`](part3/README.md).

**Part 4 (132 lessons, security and governance)** is about keeping agents safe in production: threat modelling, prompt injection, guardrails, Model Armor and Sensitive Data Protection, identity and access, secrets, data protection and privacy, safe actions (confirmation, approvals, budgets, sandboxes, SSRF), and more. See [`part4/README.md`](part4/README.md).

**Part 5 (12 long lessons, each more than one hour; production and Google Cloud)** takes one agent, a hotel assistant called StayDesk, from a laptop to real users: Google Cloud from the first click, deployment, data, speed, scale, cost, monitoring, safe releases and years of running. See [`part5/README.md`](part5/README.md).

- **Watch the course:** [Part 1: Foundations](https://www.youtube.com/playlist?list=PLDNeCbhHqMyY), [Part 2: Workflows](https://www.youtube.com/playlist?list=PLZ-Gfmv7C0po), [Part 3: Quality](https://www.youtube.com/playlist?list=PLQ1bMaaKBZPA) [Part 4: Security and governance](https://www.youtube.com/playlist?list=PLIZ462JObNbg) and [Part 5: Production and Google Cloud](https://www.youtube.com/playlist?list=PLYgDk5vXCPwc) (Parts 1 to 3 are in the Courses tab of the [Cloud Tech channel](https://www.youtube.com/@cloudtech2708/courses))
- Every agent and script shown in the videos is in [`part1/`](part1), [`part2/`](part2), [`part3/`](part3), [`part4/`](part4) and [`part5/`](part5). Each video description links to the exact folder.
- Everything runs **locally on your laptop**. The only exceptions are Part 2, lesson 29, which deploys to Google Cloud, and Part 3, lessons 23 and 24, which use Google Cloud Logging, Cloud Trace and BigQuery. Part 4 has a few Google Cloud lessons too; [`part4/README.md`](part4/README.md) lists them. Part 5 is about Google Cloud, so more of its lessons need a project; [`part5/README.md`](part5/README.md) says which.
- Model answers change from run to run, so your wording will differ from the video. That is normal.

## What you need

| | |
|---|---|
| Python | 3.11 or newer (the videos use 3.12) |
| Access to Gemini | **Option A:** a free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey) (easiest), or **Option B:** a Google Cloud project with the Vertex AI API on, and `gcloud auth application-default login` done on your laptop |
| Extras for a few lessons | `curl` and `jq` (lesson 12) |

## Set up

Mac or Linux:

```bash
git clone https://github.com/HIMANSHU17GAUR/google-adk-course.git
cd google-adk-course
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Windows (PowerShell):

```powershell
git clone https://github.com/HIMANSHU17GAUR/google-adk-course.git
cd google-adk-course
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Then open `.env` and fill in **one** of the two options (see the comments in the file). Never commit `.env`: it is already in `.gitignore`.

Check that it works:

```bash
adk --version
```

## Run an agent

An ADK agent is a folder with `__init__.py` and `agent.py`. Run commands from the **lesson folder**, the folder that contains the agent folders:

```bash
cd part1/l10_first_agent
adk run chef        # chat in the terminal
adk web             # open the web UI at http://localhost:8000 and pick "chef"
```

`adk run` and `adk web` find the `.env` file in the repository root on their own (they search the parent folders).

## Run a plain Python script

Some lessons use plain Python scripts (`part1/scripts/*.py`, `*_demo.py`, `run_teller.py`, `loop_limit.py`). These read the settings from environment variables, so load `.env` into your terminal first (from the repository root), then run each script from its own folder, as in the videos.

Mac or Linux:

```bash
set -a; source .env; set +a
cd part1/scripts
python ask.py "What is an AI agent?"
```

Windows (PowerShell):

```powershell
Get-Content .env | Where-Object { $_ -match '^\s*[^#].*=' } | ForEach-Object { $k, $v = $_ -split '=', 2; Set-Item "Env:$($k.Trim())" $v.Trim() }
cd part1\scripts
python ask.py "What is an AI agent?"
```

## Lesson map

| Lesson | Topic | Code | Video |
|---|---|---|---|
| 1 | Welcome | (no code) | [Watch](https://www.youtube.com/watch?v=FcWc25ehm6Q&list=PLDNeCbhHqMyY) |
| 2 | What is AI, really? | (no code) | [Watch](https://www.youtube.com/watch?v=wB6N5GHcdJ0&list=PLDNeCbhHqMyY) |
| 3 | How an LLM works | [`part1/scripts`](part1/scripts) | [Watch](https://www.youtube.com/watch?v=L3EAeuJqSfM&list=PLDNeCbhHqMyY) |
| 4 | Tokens, context and cost | [`part1/scripts`](part1/scripts) | [Watch](https://www.youtube.com/watch?v=drIch2BwtnE&list=PLDNeCbhHqMyY) |
| 5 | Prompts that work | [`part1/scripts`](part1/scripts) | [Watch](https://www.youtube.com/watch?v=YTfZHdNEOkg&list=PLDNeCbhHqMyY) |
| 6 | What models cannot do alone | [`part1/l06_limits`](part1/l06_limits), [`part1/scripts`](part1/scripts) | [Watch](https://www.youtube.com/watch?v=hFGJ6vUBvGM&list=PLDNeCbhHqMyY) |
| 7 | From chatbot to agent | [`part1/l07_agent_loop`](part1/l07_agent_loop) | [Watch](https://www.youtube.com/watch?v=erw2ju4-rrM&list=PLDNeCbhHqMyY) |
| 8 | Meet ADK | (no code) | [Watch](https://www.youtube.com/watch?v=Un-slGP9_D4&list=PLDNeCbhHqMyY) |
| 9 | Set up your laptop | [Set up](#set-up), [`.env.example`](.env.example) | [Watch](https://www.youtube.com/watch?v=08AoA7azf9M&list=PLDNeCbhHqMyY) |
| 10 | Your first agent | [`part1/l10_first_agent`](part1/l10_first_agent) | [Watch](https://www.youtube.com/watch?v=GrmVtDoNFc8&list=PLDNeCbhHqMyY) |
| 11 | The ADK web UI | [`part1/l11_web_ui`](part1/l11_web_ui) | [Watch](https://www.youtube.com/watch?v=I4JqI3xpD1o&list=PLDNeCbhHqMyY) |
| 12 | Four ways to run an agent | [`part1/l12_four_ways`](part1/l12_four_ways) | [Watch](https://www.youtube.com/watch?v=eNkmGH7Rdws&list=PLDNeCbhHqMyY) |
| 13 | Instructions that agents follow | [`part1/l13_instructions`](part1/l13_instructions) | [Watch](https://www.youtube.com/watch?v=ujwy9RpNgjI&list=PLDNeCbhHqMyY) |
| 14 | Tools, part 1 | [`part1/l14_tools`](part1/l14_tools) | [Watch](https://www.youtube.com/watch?v=6bnaOfhWipg&list=PLDNeCbhHqMyY) |
| 15 | Tools, part 2 | [`part1/l15_tools_2`](part1/l15_tools_2) | [Watch](https://www.youtube.com/watch?v=CeKUbd5iiIE&list=PLDNeCbhHqMyY) |
| 16 | Sessions, state and events | [`part1/l16_sessions_state`](part1/l16_sessions_state) | [Watch](https://www.youtube.com/watch?v=UFXgDhK9BlA&list=PLDNeCbhHqMyY) |
| 17 | Structured output | [`part1/l17_structured_output`](part1/l17_structured_output) | [Watch](https://www.youtube.com/watch?v=loCo4SJqlso&list=PLDNeCbhHqMyY) |
| 18 | Long-term memory | [`part1/l18_memory`](part1/l18_memory) | [Watch](https://www.youtube.com/watch?v=Upq9Gdd1xoY&list=PLDNeCbhHqMyY) |
| 19 | Callbacks | [`part1/l19_callbacks`](part1/l19_callbacks) | [Watch](https://www.youtube.com/watch?v=kxUUNlvKhkI&list=PLDNeCbhHqMyY) |
| 20 | Agent teams, part 1 | [`part1/l20_agent_teams`](part1/l20_agent_teams) | [Watch](https://www.youtube.com/watch?v=swuOWBk9i40&list=PLDNeCbhHqMyY) |
| 21 | Agent teams, part 2 | [`part1/l21_agent_teams_2`](part1/l21_agent_teams_2) | [Watch](https://www.youtube.com/watch?v=kvxl08nex5g&list=PLDNeCbhHqMyY) |
| 22 | Limits of LLM agents | [`part1/l22_limits`](part1/l22_limits) | [Watch](https://www.youtube.com/watch?v=AhLAWNzTmMs&list=PLDNeCbhHqMyY) |
| 23 | Project: help desk agent | [`part1/l23_project`](part1/l23_project) | [Watch](https://www.youtube.com/watch?v=NtMpTwyPfKY&list=PLDNeCbhHqMyY) |
| 24 | Part 1 review | (no code) | [Watch](https://www.youtube.com/watch?v=FHg3uz1c3hk&list=PLDNeCbhHqMyY) |

## Good to know

- **The model:** the code uses `gemini-3.5-flash`. The videos show `gemini-2.5-flash`, whose published retirement date on Vertex AI (20 October 2026) has passed. Only the model name changed; answers will be worded a little differently from the videos.
- **Folders ending in `_v1`** (`trip_planner_v1`, `helpdesk_v1`) are the first versions shown in the videos, with the real mistake still in them. Run them to see the problem, then compare with the fixed folder next to them.
- **Lesson 12** starts the API server on port 8080 (`adk api_server --port 8080`), so it does not clash with `adk web` on port 8000.
- **Lesson 15** `notes_mcp` starts a small local MCP server for you; `web_researcher` uses Google Search through Gemini.
  `mixed_tools_test` puts Google Search next to a function tool in one agent. In the video, `gemini-2.5-flash` rejects that with a 400 error. `gemini-3.5-flash` accepts it. The fix shown in the video, `trip_researcher` (search in its own agent, used as a tool), works with both models and is still a good way to keep search separate.
- **Lesson 16** `cart_db_demo.py` creates a local SQLite file, `carts.db`. Delete it to start fresh.
- Agents keep their `adk run` / `adk web` sessions in a `.adk` folder inside the agent folder. It is ignored by git.

## Versions

Tested with `google-adk` 2.17.0, `google-genai` 3.11.1 and `gemini-3.5-flash` on 18 December 2026 (the videos were recorded with `gemini-2.5-flash`). ADK changes quickly; if a newer version behaves differently, install the pinned versions from `requirements.txt`.

## License

[MIT](LICENSE). Use the code freely for learning and in your own projects.
