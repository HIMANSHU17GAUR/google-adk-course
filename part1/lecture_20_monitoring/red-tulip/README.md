# Red Tulip: what does your agent do all day?

The project of Lecture 20 (Google ADK course, Part 1). A small flower shop has an agent. The
bill is too high, the chat is slow, and one answer is false. We switch on the light: logs,
traces, metrics, our own notebook, and alarms.
**The shop and the people are invented.** Your numbers will look different from the ones in
the film. There are three problems in this project, on purpose. Can you find them?

## Start

    cp .env.example .env          # put in your key, or your project
    uv sync

On Windows (PowerShell), write `$env:RELEASE="2"` in its own line, and not `RELEASE=2` before
the command.

## Three switches

| Switch | What it does |
| --- | --- |
| `RELEASE=1`, `2` or `3` | the old release, the expensive one, or the repaired one |
| `SLOW=1`, `0` | the delivery partner needs 6 seconds, or answers at once |
| `PARTNER=down` | the delivery partner doesn't answer at all |

## Ask, and look inside

    uv run python -m scripts.ask "Which white roses do you have?"
    uv run python -m scripts.logs info "Where is my order T-502?"      # or: debug, plugin, json
    uv run python -m scripts.trace "Which white roses do you have?" -v
    uv run python -m scripts.own_span                                  # our own steps in the trace
    uv run python -m scripts.numbers "Where is my order T-502?"        # what ADK counts by itself
    uv run python -m scripts.first_word "Where is my order T-502?"     # when does the first word arrive?

## A whole day, the bill, and the alarm

    SLOW=0 NOTEBOOK=old.jsonl uv run python -m scripts.day 24
    RELEASE=2 NOTEBOOK=new.jsonl uv run python -m scripts.day 24
    uv run python -m scripts.report new.jsonl
    uv run python -m scripts.alarm new.jsonl
    uv run python -m scripts.dashboard old.jsonl new.jsonl             # writes dashboard.html
    uv run python -m scripts.find new.jsonl Hugo 5                     # a customer has called
    uv run python -m scripts.canary 25 old.jsonl new.jsonl             # stop, or go on?

Questions in SQL, on your own laptop:

    uv run python -m scripts.sql new.jsonl "SELECT feature, SUM(dollars) FROM notebook GROUP BY feature"

## The slow customers, and the night

    uv run python -m scripts.queue                                     # one waits, and everybody waits
    RELEASE=3 uv run python -m scripts.queue                           # repaired
    uv run python -m scripts.heartbeat 3                               # a customer who doesn't exist

## Send the traces to another program

In one terminal window:

    uv run python -m scripts.receiver

In another one:

    OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 uv run python -m scripts.send "Where is my order T-502?"

## Who knows the phone number?

    uv run python -m scripts.private
    LEVEL=DEBUG uv run python -m scripts.private

## The tests

    uv run pytest

## The folders

| Folder | What's inside |
| --- | --- |
| `agents/flower_desk` | the agent |
| `shop` | the orders, the flowers and the three tools |
| `watch` | the plugin that writes the notebook. You can copy it into your own project |
| `scripts` | one small script for each idea |
| `questions` | the questions of a normal day |

The notebook `watch.jsonl` stays on your computer. It contains no questions and no names, only
a code for each customer.
