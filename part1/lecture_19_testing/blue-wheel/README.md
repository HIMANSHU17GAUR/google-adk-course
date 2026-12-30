# Blue Wheel: is your agent really good?

The project of Lecture 19 (Google ADK course, Part 1). A small bike rental has an agent on
its web page. We test it on three floors, let a second model mark the answers, invent
customers, break the tools, improve the agent, and build a gate.
**The bike rental, the people and the bookings are invented.** Your numbers will look
different from the ones in the film. A model never answers twice in exactly the same way.

## Start

    cp .env.example .env          # put in your key, or your project
    uv sync
    export PYTHONPATH=.           # once in each terminal window

On Windows (PowerShell): `$env:PYTHONPATH="."`

## Test

    uv run pytest tests/test_shop.py       # floor one: our own code, no model
    uv run pytest tests/test_agent.py      # floor two: the real agent
    uv run pytest tests/test_talk.py       # whole conversations
    uv run python -m scripts.many 10 "Can I get an e-bike on Saturday?"

## The test sets of ADK

    uv run python -m scripts.make_set questions
    uv run adk eval agents/bike_desk evals/questions.evalset.json --config_file_path evals/words.json
    uv run adk eval agents/bike_desk evals/questions.evalset.json --config_file_path evals/judge.json
    uv run adk eval agents/bike_desk evals/questions.evalset.json --config_file_path evals/rubrics.json
    uv run adk eval agents/bike_desk evals/questions.evalset.json --config_file_path evals/own.json --num_runs 5

## Fifty questions, versions, and the gate

    uv run python -m scripts.compare fifty 1:gemini-3.5-flash-lite 4:gemini-3.5-flash-lite
    uv run python -m scripts.failed fifty_1_gemini-3.5-flash-lite
    uv run python -m scripts.test_judge                       # is the judge any good?
    uv run python -m scripts.compare exam 4:gemini-3.5-flash-lite
    uv run python -m scripts.gate exam 4:gemini-3.5-flash-lite 18

## Customers who don't exist, and broken tools

    uv run adk eval_set create agents/bike_desk customers
    uv run adk eval_set add_eval_case agents/bike_desk customers --scenarios_file evals/customers.json --session_input_file evals/customer_input.json
    uv run adk eval agents/bike_desk customers --config_file_path evals/customers_config.json --print_detailed_results
    uv run python -m scripts.broken
    uv run python -m scripts.names 5      # is it fair to everybody?
    uv run python -m scripts.race 2000    # the last bike, and two customers

## Let ADK write the instruction

    uv run adk optimize agents/bike_desk --sampler_config_file_path evals/optimize.json --optimizer_config_file_path evals/optimizer.json

It works for more than ten minutes, and it costs money. The result of my run is `versions/5.txt`.

## Record and replay

In one terminal window (the option is there twice, once for each plugin):

    uv run adk api_server --extra_plugins google.adk.cli.plugins.recordings_plugin.RecordingsPlugin --extra_plugins google.adk.cli.plugins.replay_plugin.ReplayPlugin agents

In another one:

    uv run adk conformance record recorded none
    uv run adk conformance test recorded

## The folders

| Folder | What's inside |
| --- | --- |
| `agents/bike_desk` | the agent. `instruction.txt` is version 1, with its mistakes, on purpose |
| `shop` | the bikes, the bookings and the five tools |
| `evals` | the questions as text files, and the criteria |
| `versions` | five instructions. 5 was written by `adk optimize` |
| `scripts` | one small script for each idea |
| `reports` | the results of my runs |
| `.github/workflows` | the gate that runs with each pull request |

## A hole that is still open, on purpose

Everybody can cancel the booking of everybody else. The tool never asks whose booking it is.
Please don't use it like that for a real shop. It's your homework: first write a test that is
red, and then repair the tool. Lecture 18 shows how.
