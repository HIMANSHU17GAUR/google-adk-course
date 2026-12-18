# Part 2: ADK workflows, from first graph to production

Code for **Part 2** of the free video course **"Google ADK: from zero to production AI agents"** on the YouTube channel **[Cloud Tech](https://www.youtube.com/@cloudtech2708)**.

Part 2 has **32 lessons** in six sections. It uses **ADK 2.17.1** and the **Gemini 3** models, and explains every Gemini 3 and Gemini 4 model and when to use each.

- Watch Part 2: in the Courses tab of the [Cloud Tech channel](https://www.youtube.com/@cloudtech2708/courses)
- Each video description links to its folder here.
- Everything runs **on your laptop**, except lesson 29, which deploys to Google Cloud.
- Model answers change from run to run, so your output will differ a little from the video. That is normal.

## What you need

| | |
|---|---|
| Python | 3.10 or newer (the videos use 3.12) |
| Access to Gemini | The same `.env` as Part 1: a Gemini API key, **or** a Google Cloud project with Vertex AI and `GOOGLE_CLOUD_LOCATION=global` |
| Lesson 29 only | A Google Cloud project with billing, and `gcloud` signed in |

## Set up

From the repository root, with the same virtual environment as Part 1:

```bash
pip install -r part2/requirements.txt
adk --version          # adk, version 2.17.1
```

Gemini 3 models are served from the **global** endpoint. If you use Vertex AI, keep `GOOGLE_CLOUD_LOCATION=global` in `.env`.

## How to run a lesson

Run commands from the **lesson folder** (the folder that holds the agent folders). `adk web` and `adk run` read `.env` by themselves. Plain Python scripts (`*_demo.py`, `time_it.py`, `try_it.py` and so on) read settings from environment variables, so load `.env` into your terminal first, as the main README shows under [Run a plain Python script](../README.md#run-a-plain-python-script).

```bash
cd part2/l09_parallel
adk web               # open http://localhost:8000 and pick an app
adk run loan_check    # or chat in the terminal
python time_it.py     # scripts run from the same folder
```

## Lessons

| # | Lesson | Folder | What is inside |
|---|---|---|---|
| 1 | Welcome to part 2 | (no code) | Course map and setup |
| 2 | Gemini 3 models | `scripts/` | `model_lab.py`, `thinking_lab.py`: compare models and thinking levels |
| 3 | Gemini 4, fallbacks and quotas | `l03_models/` | `ask.py`, a fallback agent, a strict agent |
| 4 | Why workflows | `l04_first_workflow/` | The same leave request as an agent and as a workflow |
| 5 | Nodes in depth | `l05_nodes/` | Cafe order with five kinds of node; two broken on purpose |
| 6 | Passing data between nodes | `l06_data/` | Parcel flow: output, message and state; the placeholder trap |
| 7 | State in depth | `l07_state/` | Cart flow: state scopes and artifacts |
| 8 | Routing | `l08_routing/` | Ticket router; the silent failure; ClassifierNode |
| 9 | Parallel branches and JoinNode | `l09_parallel/` | Loan check; blocking vs async timing; a failing branch |
| 10 | Parallel workers | `l10_workers/` | Review batch, strict vs safe price batch |
| 11 | Loops | `l11_loops/` | Slogan loop with a counter, judge loop, cycle error |
| 12 | Nested workflows and workflows as tools | `l12_nesting/` | Shop assistant with a workflow tool; returns flow |
| 13 | Workflows in YAML | `l13_yaml/` | Ticket workflow in YAML, with a test |
| 14 | Dynamic workflows | `l14_dynamic/` | Menu translation with `ctx.run_node` |
| 15 | Checkpoints and resume | `l15_checkpoints/` | What reruns after a pause; stable run ids |
| 16 | Collaborative agents | `l16_collab/` | Help desk coordinator with task and single-turn helpers |
| 17 | Mixing styles | `l17_mixing/` | Insurance claim: agent intake, then a workflow |
| 18 | Retries and timeouts | `l18_retries/` | Courier tracker with `RetryConfig`; model retries |
| 19 | Designing for failure | `l19_failures/` | Trip saga with compensation; graph fallback |
| 20 | People in the loop | `l20_hitl/` | Expense approval with `RequestInput` |
| 21 | Approvals in practice | `l21_approvals/` | Confirmation gates, credential requests, approving over HTTP |
| 22 | Durable runs | `l22_durable/` | Nightly report that resumes after a crash |
| 23 | Event-driven agents | `l23_ambient/` | Pub/Sub style ticket events, locally |
| 24 | Running workflows | `l24_running/` | Inspect every event of a run |
| 25 | Observability | `l25_observe/` | Traces and a cost plugin |
| 26 | Testing workflows | `l26_testing/` | Unit tests, graph tests with fakes, an eval set |
| 27 | Security | `l27_security/` | Prompt injection attack, limits in code, redaction plugin |
| 28 | Migrating from 1.x | `l28_migration/` | The same pipeline in ADK 1.x and 2.x style |
| 29 | Deploy to Google Cloud | `l29_deploy/` | Deploy, call (Python and curl), update and delete on Agent Runtime |
| 30 | Patterns and common mistakes | `l30_patterns/` | Six broken workflows and what ADK says |
| 31 | Capstone: build it | `l31_capstone/` | A complete refund system |
| 32 | Capstone: harden it | `l31_capstone/` | 17 tests; a manager approves the next day after a restart |

## Lesson 29: deploying (costs money)

Lesson 29 creates a real Agent Runtime instance in **your** Google Cloud project:

```bash
cd part2/l29_deploy
bash deploy.sh          # about 3 to 4 minutes
python query_remote.py  # call it from Python
bash rest_query.sh | python mask.py   # or from curl
python cleanup.py       # delete it when you are done
```

`mask.py` hides your project id, project number, account and resource ids in the output, which is handy when you record or share your screen. Delete the instance when you finish: an instance with `min_instances` of 1 or more is billed while it exists.

## Running the tests

```bash
cd part2/l26_testing && python -m pytest -q tests
cd part2/l31_capstone && python -m pytest -q tests
```

Neither needs a model or a network connection.

## Files the lessons create

Some demos create local files: SQLite session databases (`*.db`), payment ledgers (`*_ledger.json`), `processed.json` and `.adk/` folders. They are listed in `.gitignore`, and you can delete them at any time.

## License

MIT, like the rest of this repository.
