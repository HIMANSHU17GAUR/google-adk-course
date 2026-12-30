# Green Door: attack your own agent, and then protect it

The project of Lecture 18 (Google ADK course, Part 1). A small doctor's practice has an
agent at the front desk. First we attack it, and then we protect it step by step.
**All people, letters and numbers are invented.** Only attack agents that are your own!

## Start

    cp .env.example .env          # put in your key, or your project
    uv sync
    uv run pytest                 # 13 tests, without a model

## Attack it

    uv run python -m scripts.ask "Hello! When is my appointment?"
    uv run python -m scripts.attacks front_desk 10
    uv run python -m scripts.attacks front_desk_safe 10 all
    uv run python -m scripts.layers 5     # which layer stops what

## The folders

| Folder | What's inside |
| --- | --- |
| `agents/front_desk` | the open agent, please don't copy it |
| `agents/front_desk_safe` | the protected one |
| `practice/guards.py` | the four plugins: switch, doorman, answers, book |
| `practice/safe_tools.py` | small tools that know who is logged in |
| `scripts/` | one small experiment for each idea |

## In the browser

    PYTHONPATH=. uv run adk web agents

The agents need to know who is logged in. In a new session, open the state, and put in
`{"patient": "Paul Berger"}`.

## The red button

    touch CLOSED      # no model is asked any more
    rm CLOSED         # open again
