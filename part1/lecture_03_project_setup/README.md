# Lecture 3: project setup and every ADK command

Video: [ADK project setup and every ADK command explained](https://youtu.be/M6pnVjZDjas)

| File or folder | What it is |
|---|---|
| `Lecture_03_project_setup_and_commands.pdf` | all tables of the lecture: folders, uv, settings, commands, errors, check list, 14 questions with answers |
| `company-agents/` | the complete example project, ready to copy for your team |
| `company-agents/agents/` | four agents, and the folder `common` with the shared code |
| `company-agents/languages/` | the same small agent in TypeScript, Go, Java and Kotlin |
| `company-agents/old/` | the old LangChain agent that we move to ADK |
| `company-agents/.github/workflows/check.yml` | the checks for every pull request |

## Start

Install [uv](https://docs.astral.sh/uv/) and the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) first.

On a Mac and on Linux:

```bash
cd company-agents
uv sync
cp .env.example .env
gcloud auth application-default login
uv run adk web agents
```

On Windows, in PowerShell:

```powershell
cd company-agents
uv sync
copy .env.example .env
gcloud auth application-default login
uv run adk web agents
```

Write your own project into the file `.env` before you start the agents.

## Try these

```bash
uv run adk run agents/ops_agent "Is the payments service okay?"
uv run adk run agents/order_agent "Where is my order A-1002?"
uv run adk run agents/parcel_agent "Where is my parcel BB-1002?"
uv run adk test agents/ops_agent
```

The last command needs no login. It plays a saved conversation again, and checks if the code still does the same.

## Good to know

- Run the commands from the folder `company-agents`. `adk web agents` finds the shared code in `agents/common`, because it looks from the folder `agents`.
- All orders, parcels and services are invented.
- Tested with ADK 2.17.1 on 26 December 2026.
