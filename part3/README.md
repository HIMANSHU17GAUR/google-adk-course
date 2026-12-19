# Part 3: Quality — testing, evaluation and observability

Code for **Part 3** of the free video course **"Google ADK: from zero to production AI agents"** on the YouTube channel **[Cloud Tech](https://www.youtube.com/@cloudtech2708)**.

Part 3 has **27 lessons**. One agent runs through all of them: `support`, the support assistant of a small online store, with four tools (`get_order`, `track_parcel`, `refund`, `help_article`) and a guard that blocks refunds above Rs 2000. You test it, evaluate it, gate it in CI and observe it, with **ADK 2.17.1** and **Gemini 3.5 Flash** (agent and judges).

- Watch Part 3: [Google ADK · Part 3: Quality](https://www.youtube.com/playlist?list=PLQ1bMaaKBZPA), also in the Courses tab of the [Cloud Tech channel](https://www.youtube.com/@cloudtech2708/courses)
- Each video description links to its folder here.
- Everything runs **on your laptop**, except lessons 23 and 24, which use Google Cloud.
- Model answers and judge scores change from run to run, so your numbers will differ a little from the video. Lesson 14 explains why, and how to measure it.

## What you need

| | |
|---|---|
| Python | 3.10 or newer (the videos use 3.12) |
| Access to Gemini | The same `.env` as Parts 1 and 2: a Gemini API key, **or** a Google Cloud project with Vertex AI and `GOOGLE_CLOUD_LOCATION=global` |
| Lessons 20 to 22 | `jq`, [otel-tui](https://github.com/ymtdzzz/otel-tui), Prometheus 3 and Grafana (on a Mac: `brew install jq otel-tui prometheus grafana`) |
| Lessons 23 and 24 | A Google Cloud project with billing, `gcloud` signed in, and the roles named in the lesson |

## Set up

From the repository root, with the same virtual environment as Parts 1 and 2:

```bash
pip install -r part3/requirements.txt
adk --version          # adk, version 2.17.1
```

Install OpenTelemetry through ADK's `otel` extra, as above. Installing exporter packages on their own can pull newer OpenTelemetry versions than ADK supports.

## How to run a lesson

Run commands from the **lesson folder**. `adk web`, `adk run`, `adk eval` and `adk test` read `.env` by themselves. Plain Python scripts read settings from environment variables, so load `.env` into your terminal first, as the main README shows under [Run a plain Python script](../README.md#run-a-plain-python-script).

```bash
cd part3/l07_run_evals
adk eval support evals/basics.evalset.json --config_file_path evals/eval_config.json
python show_results.py
```

Lesson 15 (custom metrics) needs `PYTHONPATH=.` in front of `adk eval`, so ADK can import `quality_checks.py`.

The shell scripts (`monitoring/start.sh`, `monitoring/stop.sh`, `quality_gate.sh`) may not be executable after you download them. Run them with `bash`, for example `bash quality_gate.sh`, or make them executable once with `chmod +x`.

## Lessons

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 1 | Welcome to Part 3: what quality means | [Watch](https://www.youtube.com/watch?v=U0mI-RE3hTg&list=PLQ1bMaaKBZPA) | `l01_support/` | The support agent; one subtle failure |
| 2 | Why agents are hard to test | [Watch](https://www.youtube.com/watch?v=J6dKCs5szqU&list=PLQ1bMaaKBZPA) | `l02_variation/` | `ask_many.py`: one question, ten answers |
| 3 | Unit-testing tools | [Watch](https://www.youtube.com/watch?v=M1qzkJVY8RU&list=PLQ1bMaaKBZPA) | `l03_tool_tests/` | pytest and coverage for the store tools |
| 4 | A fake model | [Watch](https://www.youtube.com/watch?v=6cx483uxG30&list=PLQ1bMaaKBZPA) | `l04_fake_model/` | A scripted `BaseLlm` to test the agent loop offline |
| 5 | Golden sessions with `adk test` | [Watch](https://www.youtube.com/watch?v=ebOe47ytIFQ&list=PLQ1bMaaKBZPA) | `l05_golden/` | Recorded sessions, replay, a teammate's change |
| 6 | Eval sets | [Watch](https://www.youtube.com/watch?v=ccp3fcGb_wo&list=PLQ1bMaaKBZPA) | `l06_evalsets/` | Eval set anatomy; the Evals tab of `adk web` |
| 7 | Running evals and reading results | [Watch](https://www.youtube.com/watch?v=f1MVuQiK6Pg&list=PLQ1bMaaKBZPA) | `l07_run_evals/` | `adk eval`, `show_results.py`, detailed results |
| 8 | Trajectory | [Watch](https://www.youtube.com/watch?v=y-wcNyIkK58&list=PLQ1bMaaKBZPA) | `l08_trajectory/` | EXACT, IN_ORDER, ANY_ORDER, argument matching |
| 9 | Response quality | [Watch](https://www.youtube.com/watch?v=bPuAymeGSgI&list=PLQ1bMaaKBZPA) | `l09_response/` | Word overlap vs the AI judge; testing the judge |
| 10 | Rubrics | [Watch](https://www.youtube.com/watch?v=NXIfo3NGkY8&list=PLQ1bMaaKBZPA) | `l10_rubrics/` | Answer and tool-use rubrics; a polite agent |
| 11 | Grounding | [Watch](https://www.youtube.com/watch?v=otH6jrCLNKk&list=PLQ1bMaaKBZPA) | `l11_grounding/` | Tempting questions; three agents; `hallucinations_v1` |
| 12 | Speed and cost | [Watch](https://www.youtube.com/watch?v=iMugUSdTNYQ&list=PLQ1bMaaKBZPA) | `l12_efficiency/` | Tokens, model calls, seconds; thinking levels |
| 13 | Simulated customers | [Watch](https://www.youtube.com/watch?v=u9duawjypXQ&list=PLQ1bMaaKBZPA) | `l13_simulation/` | Conversation scenarios and the user simulator |
| 14 | Repeated runs | [Watch](https://www.youtube.com/watch?v=_BSVxCFeA1E&list=PLQ1bMaaKBZPA) | `l14_repeats/` | `num_runs`, pass@k and pass^k |
| 15 | Custom metrics | [Watch](https://www.youtube.com/watch?v=PJo6oWUyel8&list=PLQ1bMaaKBZPA) | `l15_custom/` | `quality_checks.py`: budgets and rules in code |
| 16 | Building an eval dataset | [Watch](https://www.youtube.com/watch?v=U0n_vpAiHX8&list=PLQ1bMaaKBZPA) | `l16_dataset/` | 15 cases, tags, coverage grid, stable split |
| 17 | Choosing a model | [Watch](https://www.youtube.com/watch?v=rW3OYYo4nA4&list=PLQ1bMaaKBZPA) | `l17_compare/` | Five candidates, cost per 1,000 chats, risk |
| 18 | Prompt optimization | [Watch](https://www.youtube.com/watch?v=vv0RrP9pMZU&list=PLQ1bMaaKBZPA) | `l18_optimize/` | `adk optimize` (GEPA) and reviewing its result |
| 19 | Quality gates in CI | [Watch](https://www.youtube.com/watch?v=uYewOkZwGRE&list=PLQ1bMaaKBZPA) | `l19_ci/` | pytest markers, `AgentEvaluator`, a GitHub Actions workflow |
| 20 | Logs that help | [Watch](https://www.youtube.com/watch?v=fiAwXbt5DB4&list=PLQ1bMaaKBZPA) | `l20_logging/` | LoggingPlugin, a JSON log plugin with masking, `jq` |
| 21 | Tracing | [Watch](https://www.youtube.com/watch?v=DPcbzo9f2bs&list=PLQ1bMaaKBZPA) | `l21_tracing/` | OpenTelemetry, otel-tui, a custom span, trace ids in logs |
| 22 | Metrics and dashboards | [Watch](https://www.youtube.com/watch?v=C5ronq21YFQ&list=PLQ1bMaaKBZPA) | `l22_dashboards/` | Prometheus over OTLP, a Grafana dashboard, business metrics |
| 23 | Cloud Logging and Cloud Trace | [Watch](https://www.youtube.com/watch?v=R-7o9SSToNA&list=PLQ1bMaaKBZPA) | `l23_cloud_trace/` | Google Cloud exporters, log fields, permissions check |
| 24 | Agent analytics in BigQuery | [Watch](https://www.youtube.com/watch?v=Edcyc4FP1rk&list=PLQ1bMaaKBZPA) | `l24_bigquery/` | The BigQuery plugin, privacy formatter, SQL |
| 25 | Quality in production | [Watch](https://www.youtube.com/watch?v=jbY0XAS5UrQ&list=PLQ1bMaaKBZPA) | `l25_production/` | Nightly judges on stored sessions, feedback, draft cases |
| 26 | Capstone: a quality gate | [Watch](https://www.youtube.com/watch?v=YiLeHlopZbQ&list=PLQ1bMaaKBZPA) | `l26_capstone/` | `quality_gate.sh`: tests, replays, evals and budgets |
| 27 | Review and interview practice | [Watch](https://www.youtube.com/watch?v=fQ6qO9tbzMc&list=PLQ1bMaaKBZPA) | (no code) | |

## Lessons 23 and 24: Google Cloud (costs money)

- Lesson 23 sends traces and logs to your project. The identity you use needs **Cloud Trace Agent** (`roles/cloudtrace.agent`) and **Logs Writer** (`roles/logging.logWriter`). `check_access.py` tells you which one is missing.
- Lesson 24 creates a BigQuery dataset. `python dataset.py delete` removes it when you are done.
- The scripts print only what the lesson needs, never project ids or account names.

## Files the lessons create

Runs leave files such as `logs/`, `runs/`, `monitoring/data/`, `*.db` and `.adk/` in the lesson folders. They are listed in `.gitignore`, and you can delete them at any time.
