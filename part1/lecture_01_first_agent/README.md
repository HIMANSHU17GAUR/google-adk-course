# Lecture 1: your first working agent

Video: [Agentic AI and Google ADK from zero: your first working agent](https://youtu.be/8HyJMey3mTM)

The on call assistant of the online shop Blue Basket. One agent, one tool.
The shop and its numbers are invented for this course.

| File | What it is |
|---|---|
| `ops_agent/tools.py` | the tool: a Python function that returns the health of a service |
| `ops_agent/agent.py` | the agent: model, name, description, instruction, tools |
| `ops_agent/env_example.txt` | example settings, copy it to `.env` |
| `ops_agent/.gitignore` | keeps `.env` out of Git |

## Run it on a Mac or Linux

```bash
mkdir adk-course
cd adk-course
python3 -m venv .venv
source .venv/bin/activate
pip install google-adk==2.17.1
```

Copy the folder `ops_agent` into `adk-course`. Copy `env_example.txt` to `.env` and fill it in. Then:

```bash
adk run ops_agent
adk web
```

## The same on Windows

| Step | Command |
|---|---|
| Python version | `python --version` |
| Make the box | `python -m venv .venv` |
| Open the box, PowerShell | `.venv\Scripts\activate` |
| Scripts are not allowed? Use the Command Prompt | `.venv\Scripts\activate.bat` |
| See the files | `dir` |
| Which Python is used | `where.exe python` |
| Where am I, Command Prompt | `cd` |

The Windows commands come from the official Python guide. They were not tested on a Windows computer for this lecture.

## Needed

Python 3.11 or newer. ADK 2.17.1. The model `gemini-3.8-flash`.
