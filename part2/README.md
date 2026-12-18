# Part 2: ADK workflows, from first graph to production

Code for **Part 2** of the free video course **"Google ADK: from zero to production AI agents"** on the YouTube channel **[Cloud Tech](https://www.youtube.com/@cloudtech2708)**.

Part 2 has **32 lessons** in six sections. It uses **ADK 2.17.1** and the **Gemini 3** models, and explains every Gemini 3 and Gemini 4 model and when to use each.

- **Watch Part 2:** [Google ADK: from zero to production AI agents · Part 2: Workflows](https://www.youtube.com/playlist?list=PLZ-Gfmv7C0po) (also in the Courses tab of the [Cloud Tech channel](https://www.youtube.com/@cloudtech2708/courses))
- Each video description links to its folder here.
- Next: [Part 3: Quality](../part3) (testing, evaluation and observability), [videos](https://www.youtube.com/playlist?list=PLQ1bMaaKBZPA).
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

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 1 | Welcome to part 2 | [Watch](https://www.youtube.com/watch?v=X84MzS39Qjw&list=PLZ-Gfmv7C0po) | (no code) | Course map and setup |
| 2 | Gemini 3 models | [Watch](https://www.youtube.com/watch?v=fPqC2XLcv-c&list=PLZ-Gfmv7C0po) | [`scripts`](scripts) | `model_lab.py`, `thinking_lab.py`: compare models and thinking levels |
| 3 | Gemini 4, fallbacks and quotas | [Watch](https://www.youtube.com/watch?v=1dtlZBRtcNw&list=PLZ-Gfmv7C0po) | [`l03_models`](l03_models) | `ask.py`, a fallback agent, a strict agent |
| 4 | Why workflows | [Watch](https://www.youtube.com/watch?v=PJsxUSofhN4&list=PLZ-Gfmv7C0po) | [`l04_first_workflow`](l04_first_workflow) | The same leave request as an agent and as a workflow |
| 5 | Nodes in depth | [Watch](https://www.youtube.com/watch?v=GoNRB0gnuYY&list=PLZ-Gfmv7C0po) | [`l05_nodes`](l05_nodes) | Cafe order with five kinds of node; two broken on purpose |
| 6 | Passing data between nodes | [Watch](https://www.youtube.com/watch?v=qsnwgNaI0dk&list=PLZ-Gfmv7C0po) | [`l06_data`](l06_data) | Parcel flow: output, message and state; the placeholder trap |
| 7 | State in depth | [Watch](https://www.youtube.com/watch?v=nAsf7M9C-fQ&list=PLZ-Gfmv7C0po) | [`l07_state`](l07_state) | Cart flow: state scopes and artifacts |
| 8 | Routing | [Watch](https://www.youtube.com/watch?v=8y0ba7JTFTA&list=PLZ-Gfmv7C0po) | [`l08_routing`](l08_routing) | Ticket router; the silent failure; ClassifierNode |
| 9 | Parallel branches and JoinNode | [Watch](https://www.youtube.com/watch?v=Z1qB1tVm8yU&list=PLZ-Gfmv7C0po) | [`l09_parallel`](l09_parallel) | Loan check; blocking vs async timing; a failing branch |
| 10 | Parallel workers | [Watch](https://www.youtube.com/watch?v=CdoC8XJ1eDs&list=PLZ-Gfmv7C0po) | [`l10_workers`](l10_workers) | Review batch, strict vs safe price batch |
| 11 | Loops | [Watch](https://www.youtube.com/watch?v=gz9RjnYLgMA&list=PLZ-Gfmv7C0po) | [`l11_loops`](l11_loops) | Slogan loop with a counter, judge loop, cycle error |
| 12 | Nested workflows and workflows as tools | [Watch](https://www.youtube.com/watch?v=98S-HmxPWcA&list=PLZ-Gfmv7C0po) | [`l12_nesting`](l12_nesting) | Shop assistant with a workflow tool; returns flow |
| 13 | Workflows in YAML | [Watch](https://www.youtube.com/watch?v=ErMevjOPx60&list=PLZ-Gfmv7C0po) | [`l13_yaml`](l13_yaml) | Ticket workflow in YAML, with a test |
| 14 | Dynamic workflows | [Watch](https://www.youtube.com/watch?v=jCgUzcU46Jo&list=PLZ-Gfmv7C0po) | [`l14_dynamic`](l14_dynamic) | Menu translation with `ctx.run_node` |
| 15 | Checkpoints and resume | [Watch](https://www.youtube.com/watch?v=EXg6bYvZY_0&list=PLZ-Gfmv7C0po) | [`l15_checkpoints`](l15_checkpoints) | What reruns after a pause; stable run ids |
| 16 | Collaborative agents | [Watch](https://www.youtube.com/watch?v=6T8dlPU9D1o&list=PLZ-Gfmv7C0po) | [`l16_collab`](l16_collab) | Help desk coordinator with task and single-turn helpers |
| 17 | Mixing styles | [Watch](https://www.youtube.com/watch?v=CRGrey5trkI&list=PLZ-Gfmv7C0po) | [`l17_mixing`](l17_mixing) | Insurance claim: agent intake, then a workflow |
| 18 | Retries and timeouts | [Watch](https://www.youtube.com/watch?v=csdUZeSs5f4&list=PLZ-Gfmv7C0po) | [`l18_retries`](l18_retries) | Courier tracker with `RetryConfig`; model retries |
| 19 | Designing for failure | [Watch](https://www.youtube.com/watch?v=5GN4jdPYfOw&list=PLZ-Gfmv7C0po) | [`l19_failures`](l19_failures) | Trip saga with compensation; graph fallback |
| 20 | People in the loop | [Watch](https://www.youtube.com/watch?v=3KkQ8fV1zAA&list=PLZ-Gfmv7C0po) | [`l20_hitl`](l20_hitl) | Expense approval with `RequestInput` |
| 21 | Approvals in practice | [Watch](https://www.youtube.com/watch?v=WjwvZ-mmtS4&list=PLZ-Gfmv7C0po) | [`l21_approvals`](l21_approvals) | Confirmation gates, credential requests, approving over HTTP |
| 22 | Durable runs | [Watch](https://www.youtube.com/watch?v=-MOXHNinTxc&list=PLZ-Gfmv7C0po) | [`l22_durable`](l22_durable) | Nightly report that resumes after a crash |
| 23 | Event-driven agents | [Watch](https://www.youtube.com/watch?v=nqTeIYA3xAE&list=PLZ-Gfmv7C0po) | [`l23_ambient`](l23_ambient) | Pub/Sub style ticket events, locally |
| 24 | Running workflows | [Watch](https://www.youtube.com/watch?v=ZgXvNCUPd3k&list=PLZ-Gfmv7C0po) | [`l24_running`](l24_running) | Inspect every event of a run |
| 25 | Observability | [Watch](https://www.youtube.com/watch?v=CbKxBdFKuWM&list=PLZ-Gfmv7C0po) | [`l25_observe`](l25_observe) | Traces and a cost plugin |
| 26 | Testing workflows | [Watch](https://www.youtube.com/watch?v=tK3d29cVbCc&list=PLZ-Gfmv7C0po) | [`l26_testing`](l26_testing) | Unit tests, graph tests with fakes, an eval set |
| 27 | Security | [Watch](https://www.youtube.com/watch?v=2O_CkiribOc&list=PLZ-Gfmv7C0po) | [`l27_security`](l27_security) | Prompt injection attack, limits in code, redaction plugin |
| 28 | Migrating from 1.x | [Watch](https://www.youtube.com/watch?v=V71j-wWmM0Q&list=PLZ-Gfmv7C0po) | [`l28_migration`](l28_migration) | The same pipeline in ADK 1.x and 2.x style |
| 29 | Deploy to Google Cloud | [Watch](https://www.youtube.com/watch?v=EuHPDlHd6xg&list=PLZ-Gfmv7C0po) | [`l29_deploy`](l29_deploy) | Deploy, call (Python and curl), update and delete on Agent Runtime |
| 30 | Patterns and common mistakes | [Watch](https://www.youtube.com/watch?v=PzNPJY1iBwQ&list=PLZ-Gfmv7C0po) | [`l30_patterns`](l30_patterns) | Six broken workflows and what ADK says |
| 31 | Capstone: build it | [Watch](https://www.youtube.com/watch?v=SZJ8q91xhwM&list=PLZ-Gfmv7C0po) | [`l31_capstone`](l31_capstone) | A complete refund system |
| 32 | Capstone: harden it | [Watch](https://www.youtube.com/watch?v=qgvJHgX4qZo&list=PLZ-Gfmv7C0po) | [`l31_capstone`](l31_capstone) | 17 tests; a manager approves the next day after a restart |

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
