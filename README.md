# Google ADK: from zero to production AI agents (course code)

Hands-on code for the free video course **"Google ADK: from zero to production AI agents"** on the YouTube channel **[Cloud Tech](https://www.youtube.com/@cloudtech2708)**.

**Himanshu Gaur** on LinkedIn: [linkedin.com/in/higa17](https://www.linkedin.com/in/higa17)

## Start here: full hands-on videos

| Video | Code and guide | What you build |
|---|---|---|
| [Build & deploy a real AI agent](https://youtu.be/EyAF_1S5ntg) (32 min) | [`hands_on/incident-agent`](hands_on/incident-agent) | Three agents that find out why a service is broken and repair it after your approval. ADK Web, Agent Runtime, Gemini Enterprise |
| [One MCP server, two AI agents](https://youtu.be/w-QBnVrDY_8) (31 min) | [`hands_on/shared-toolbox`](hands_on/shared-toolbox) | One toolbox (MCP server) for two agents. Test it by hand, connect both agents, then repair one line that helps both. BigQuery, MCP Inspector, ADK Web |

## The course

The course starts from zero (no AI or coding background needed) and goes all the way to how senior architects design secure, reliable agents with Google's [Agent Development Kit (ADK)](https://google.github.io/adk-docs/).

**Part 1 (22 long lectures, new edition)** starts from zero: agents and Google Cloud basics, all Gemini models, project setup, the web UI, tools, company knowledge, MCP, sessions, memory, teams, workflows, voice, safety, tests, monitoring, and production inside and outside Google Cloud. New lectures are added one by one. See [`part1/README.md`](part1/README.md).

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

An ADK agent is a folder with an `agent.py`. Run the commands from the folder that contains the agent folder:

```bash
cd part1/lecture_01_first_agent
adk run ops_agent        # chat in the terminal
adk web                  # open the web UI at http://localhost:8000 and pick "ops_agent"
```

`adk run` and `adk web` find the `.env` file in the repository root on their own (they search the parent folders). Each lecture and lesson folder has its own guide.

## Run a plain Python script

Some lessons use plain Python scripts, for example `token_count.py` or files with the ending `_demo.py`. These read the settings from environment variables, so load `.env` into your terminal first (from the repository root), then run each script from its own folder, as in the videos.

Mac or Linux:

```bash
set -a; source .env; set +a
cd part1/lecture_02_gemini_models
python token_count.py
```

Windows (PowerShell):

```powershell
Get-Content .env | Where-Object { $_ -match '^\s*[^#].*=' } | ForEach-Object { $k, $v = $_ -split '=', 2; Set-Item "Env:$($k.Trim())" $v.Trim() }
cd part1\lecture_02_gemini_models
python token_count.py
```

## Part 1: the lectures

| Lecture | Topic | Code |
|---|---|---|
| 1 | [Agentic AI and Google ADK from zero: your first working agent](https://youtu.be/8HyJMey3mTM) | [`lecture_01_first_agent`](part1/lecture_01_first_agent) |
| 2 | [All Gemini models: Gemini 3 and Gemini 4, one by one](https://youtu.be/xQ9Rs-Qh1Cs) | [`lecture_02_gemini_models`](part1/lecture_02_gemini_models) |
| 3 | [ADK project setup and every ADK command explained](https://youtu.be/M6pnVjZDjas) | [`lecture_03_project_setup`](part1/lecture_03_project_setup) |
| 4 | [The ADK Web UI: every tab, every button](https://youtu.be/bc0KQumeMJg) | [`lecture_04_web_ui`](part1/lecture_04_web_ui) |
| 5 | [Every way to run an ADK agent](https://youtu.be/fOL6k5qocQY) | [`lecture_05_ways_to_run`](part1/lecture_05_ways_to_run) |
| 6 | [Every setting of an ADK agent](https://youtu.be/AbCJ_WL_dco) | [`lecture_06_agent_settings`](part1/lecture_06_agent_settings) |
| 7 | [Connect any model to ADK: Gemini, Claude, OpenAI and local models](https://youtu.be/YjxLq4pZ3eU) | [`lecture_07_any_model`](part1/lecture_07_any_model) |
| 8 | [Your own tools in ADK](https://youtu.be/M76bmU3vipU) | [`lecture_08_own_tools`](part1/lecture_08_own_tools) |
| 9 | [Ready made tools and company knowledge](https://youtu.be/GaaBkYF0Zf8) | [`lecture_09_company_knowledge`](part1/lecture_09_company_knowledge) |
| 10 | [MCP, OpenAPI, tool login and human approval](https://youtu.be/-Olyxfuk284) | [`lecture_10_mcp_login_approval`](part1/lecture_10_mcp_login_approval) |
| 11 | [Skills and safe code execution](https://youtu.be/29SogaLs86I) | [`lecture_11_skills_code`](part1/lecture_11_skills_code) |
| 12 | [Sessions, state and events](https://youtu.be/7qkdo7RCJtI) | [`lecture_12_sessions_state`](part1/lecture_12_sessions_state) |
| 13 | [Memory, files and long conversations](https://youtu.be/ybAMcfb_svo) | [`lecture_13_memory_files`](part1/lecture_13_memory_files) |
| 14 | [Teams of agents](https://youtu.be/vUhDqEtCcug) | [`lecture_14_agent_teams`](part1/lecture_14_agent_teams) |
| 15 | [Graph workflows in ADK 2](https://youtu.be/hzZwejluJIE) | [`lecture_15_workflows`](part1/lecture_15_workflows) |
| 16 | [Live and voice agents](https://youtu.be/7le3CM6fhJI) | [`lecture_16_live_voice`](part1/lecture_16_live_voice) |
| 17 | [Agents that work with other systems](https://youtu.be/DaRw0MUXa0g) | [`lecture_17_other_systems`](part1/lecture_17_other_systems) |
| 18 | [Safety: callbacks, plugins and guardrails](https://youtu.be/HhzrdMl1B3s) | [`lecture_18_safety`](part1/lecture_18_safety) |
| 19 | [Testing and improving an agent](https://youtu.be/44BuhlirqKE) | [`lecture_19_testing`](part1/lecture_19_testing) |
| 20 | [Watching an agent: logs, metrics and traces](https://youtu.be/2GMmpxBW-0U) | [`lecture_20_monitoring`](part1/lecture_20_monitoring) |
| 21 | [From laptop to production on Google Cloud](https://youtu.be/o-n7J8dC7so) | [`lecture_21_production_google_cloud`](part1/lecture_21_production_google_cloud) |
| 22 | [Agents outside Google Cloud, and every connection](https://youtu.be/KWyW-zM94hw) | [`lecture_22_outside_google_cloud`](part1/lecture_22_outside_google_cloud) |

## Versions

Tested with `google-adk` 2.17.0, `google-genai` 3.11.1 and `gemini-3.5-flash` on 18 December 2026 (the videos were recorded with `gemini-2.5-flash`). ADK changes quickly; if a newer version behaves differently, install the pinned versions from `requirements.txt`.

## License

[MIT](LICENSE). Use the code freely for learning and in your own projects.
