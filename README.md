# Google ADK: from zero to production AI agents (course code)

Hands-on code for the free video course **"Google ADK: from zero to production AI agents"** on the YouTube channel **[Cloud Tech](https://www.youtube.com/@cloudtech2708)**.

The course starts from zero (no AI or coding background needed) and goes all the way to how senior architects design secure, reliable agents with Google's [Agent Development Kit (ADK)](https://google.github.io/adk-docs/).

**Part 1 (24 lessons, about 3.5 hours)** covers AI and LLM basics, then LLM agents with ADK: tools, sessions and state, structured output, memory, callbacks, agent teams, the limits of agents, and a complete help desk project.

- Watch the course: **COURSE_LINK**
- Every agent and script shown in the videos is in [`part1/`](part1). Each video description links to the exact folder.
- Everything runs **locally on your laptop**. Nothing is deployed to the cloud.
- Model answers change from run to run, so your wording will differ from the video. That is normal.

## What you need

| | |
|---|---|
| Python | 3.10 or newer (the videos use 3.12) |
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
| 1 | Welcome | (no code) | VIDEO_01 |
| 2 | What is AI, really? | (no code) | VIDEO_02 |
| 3 | How an LLM works | [`part1/scripts`](part1/scripts) | VIDEO_03 |
| 4 | Tokens, context and cost | [`part1/scripts`](part1/scripts) | VIDEO_04 |
| 5 | Prompts that work | [`part1/scripts`](part1/scripts) | VIDEO_05 |
| 6 | What models cannot do alone | [`part1/l06_limits`](part1/l06_limits), [`part1/scripts`](part1/scripts) | VIDEO_06 |
| 7 | From chatbot to agent | [`part1/l07_agent_loop`](part1/l07_agent_loop) | VIDEO_07 |
| 8 | Meet ADK | (no code) | VIDEO_08 |
| 9 | Set up your laptop | [Set up](#set-up), [`.env.example`](.env.example) | VIDEO_09 |
| 10 | Your first agent | [`part1/l10_first_agent`](part1/l10_first_agent) | VIDEO_10 |
| 11 | The ADK web UI | [`part1/l11_web_ui`](part1/l11_web_ui) | VIDEO_11 |
| 12 | Four ways to run an agent | [`part1/l12_four_ways`](part1/l12_four_ways) | VIDEO_12 |
| 13 | Instructions that agents follow | [`part1/l13_instructions`](part1/l13_instructions) | VIDEO_13 |
| 14 | Tools, part 1 | [`part1/l14_tools`](part1/l14_tools) | VIDEO_14 |
| 15 | Tools, part 2 | [`part1/l15_tools_2`](part1/l15_tools_2) | VIDEO_15 |
| 16 | Sessions, state and events | [`part1/l16_sessions_state`](part1/l16_sessions_state) | VIDEO_16 |
| 17 | Structured output | [`part1/l17_structured_output`](part1/l17_structured_output) | VIDEO_17 |
| 18 | Long-term memory | [`part1/l18_memory`](part1/l18_memory) | VIDEO_18 |
| 19 | Callbacks | [`part1/l19_callbacks`](part1/l19_callbacks) | VIDEO_19 |
| 20 | Agent teams, part 1 | [`part1/l20_agent_teams`](part1/l20_agent_teams) | VIDEO_20 |
| 21 | Agent teams, part 2 | [`part1/l21_agent_teams_2`](part1/l21_agent_teams_2) | VIDEO_21 |
| 22 | Limits of LLM agents | [`part1/l22_limits`](part1/l22_limits) | VIDEO_22 |
| 23 | Project: help desk agent | [`part1/l23_project`](part1/l23_project) | VIDEO_23 |
| 24 | Part 1 review | (no code) | VIDEO_24 |

## Good to know

- **Folders ending in `_v1`** (`trip_planner_v1`, `helpdesk_v1`) are the first versions shown in the videos, with the real mistake still in them. Run them to see the problem, then compare with the fixed folder next to them.
- **Lesson 12** starts the API server on port 8080 (`adk api_server --port 8080`), so it does not clash with `adk web` on port 8000.
- **Lesson 15** `notes_mcp` starts a small local MCP server for you; `web_researcher` uses Google Search through Gemini.
- **Lesson 16** `cart_db_demo.py` creates a local SQLite file, `carts.db`. Delete it to start fresh.
- Agents keep their `adk run` / `adk web` sessions in a `.adk` folder inside the agent folder. It is ignored by git.

## Versions

Tested with `google-adk` 2.17.0, `google-genai` 3.11.1 and `gemini-2.5-flash`. ADK changes quickly; if a newer version behaves differently, install the pinned versions from `requirements.txt`.

## License

[MIT](LICENSE). Use the code freely for learning and in your own projects.
