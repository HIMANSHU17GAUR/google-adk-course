# Part 5, video 10: Logs, metrics, traces and alerts

In this video we follow one slow guest from the page to the database, write good log lines, set alerts, and check if the answers are right.

Watch the video: https://youtu.be/0QcJ3migKZ8

StayDesk is the assistant of two small hotels. The hotels, the guests, the busy evening and the bad night are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`s1_records`](s1_records) | What ADK writes by itself, and where the words of the guest go | Nothing |
| [`s2_tree`](s2_tree) | One answer as a tree of spans, and when a span is red | Nothing |
| [`s3_logs`](s3_logs) | Bad and good log lines, a small search program, and a code instead of a name | Nothing |
| [`s4_follow`](s4_follow) | One guest, from the page to the database | PostgreSQL |
| [`s5_private`](s5_private) | Two filters for private data, and the right place for them | Nothing |
| [`s6_numbers`](s6_numbers) | One evening in numbers: which tool fails, and in which hotel? | Nothing |
| [`s7_promise`](s7_promise) | A goal, a budget for mistakes, and four kinds of alerts | Nothing |
| [`s8_quality`](s8_quality) | Is the answer right? Rules, a sample, thumbs and a judge | Nothing |
| [`s9_plugins`](s9_plugins) | The rows of the BigQuery plugin, with our filter | Nothing. `questions.sql` needs Google Cloud |
| [`s10_night`](s10_night) | A bad night: the log, four questions and a runbook | Nothing. `lock.py` and `who_blocks.py` need PostgreSQL |
| [`s11_export`](s11_export) | How traces, metrics and logs leave the program, and how they get lost | Nothing. `to_cloud.py` needs Google Cloud |
| [`s13_own_number`](s13_own_number) | Our own counter for tool calls | Nothing |

- "Nothing" means: no account, no key and no cost. You only need Python and the libraries.
- "PostgreSQL" is a free database program. You install it on your laptop. It needs no account and no key.
- "Google Cloud" means: you need a project, and it can cost a little. There are only two such files. We did not run them, and you can leave them out.
- There is no folder `s12`. Nothing is missing.

This lesson does not need Gemini.

## Set up

### Python

You need Python 3.11 or newer. The video uses Python 3.12. Open a terminal in this folder (`lesson_10_seeing`). You do not need your `.env` file here.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

In `requirements.txt`, ADK has two extra parts. `gcp` brings the exporter for `s11_export`. The normal package cannot send anything. `bigquery-analytics` is for `s9_plugins`. The two parts bring many packages, so this can take some minutes.

**You have Windows?** Use WSL. This is a Linux terminal inside Windows. Then follow the Linux commands.

### PostgreSQL, for two folders

The video uses version 17. You need version 15 or newer. Did you install it for lesson 6, 7 or 8? Then you only need the line with `export`.

Mac, with [Homebrew](https://brew.sh):

```bash
brew install postgresql@17
export PATH="$(brew --prefix)/opt/postgresql@17/bin:$PATH"
```

Linux (Ubuntu or Debian):

```bash
sudo apt update
sudo apt install postgresql
export PATH="$(ls -d /usr/lib/postgresql/*/bin | tail -1):$PATH"
```

The line with `export` tells your terminal where the programs are. Now look if it works:

```bash
pg_ctl --version
```

### Each new terminal

Activate Python again, and type the line with `export` again. On a Mac, also type this once. Then the terminal ignores the words after `#`, and you can paste the commands below:

```bash
setopt interactive_comments
```

## The commands, in the order of the video

Each block starts in the folder `lesson_10_seeing`. Three blocks do not, and there the text says so. Your times, chat numbers and trace IDs will be different from the video.

### 1. Three kinds of evidence, and one guest

**What ADK writes by itself.**

```bash
cd s2_tree
python tree.py price                       # one answer as a tree
python tree.py dog                         # not in the video: a longer answer
cd ..

cd s1_records
python attributes.py generate_content      # the facts on one model call
python attributes.py execute_tool          # the facts on one tool call
cd ..

cd s2_tree
python failed.py                           # a tool fails in four ways
cd ..

cd s1_records
python own_numbers.py                      # the metrics of ADK
cd ..
```

Our own span, `database free rooms`, is in `s2_tree/desk.py`.

**How the evidence gets out.** Here a tiny collector runs on your laptop. It only counts what arrives.

```bash
cd s11_export
python send.py               # one address, and all three kinds arrive
python lost.py               # the program suddenly ends
python web_end.py            # not on the screen: the web server ends
cd ..
```

The code for Google Cloud is in `s11_export/to_cloud.py`. See "Use it in Google Cloud" below.

**One guest, from the page to the database.** First start our own small server:

```bash
bash pg.sh start
```

You see `accepting connections`. The first time, it makes a new, empty server in the folder `pgdata`. Only your laptop can reach it, on port 55830. It has no password, and it writes every query into its log. Never do this on a real server.

Now twelve guests ask for a price. While Asha asks, the script locks the table:

```bash
cd s4_follow
python guests.py             # about ten seconds
```

At the end of the line of `asha` you see her reference: eight letters and digits. Each run makes new ones. You are still in `s4_follow`. Type yours here:

```bash
python follow.py 1a2b3c4d    # write your reference, and not this one
```

And the same evening without the header, also in `s4_follow`. It has a new reference, too:

```bash
python guests.py off
python follow.py 1a2b3c4d    # write the new reference
cd ..
```

**The small number at the end of the header.**

```bash
cd s11_export
python flag.py
OTEL_TRACES_SAMPLER=always_on python flag.py
cd ..
```

### 2. Good log lines

**Bad lines, good lines.**

```bash
cd s3_logs
python bad_and_good.py       # the same failure, written in two ways
python one_line.py           # five ways to write, and one works
python web_lines.py          # not on the screen: the lines of the web server
cd ..
```

The formatter is in `as_json.py`, and the plugin is in `logbook.py`.

**Five guests, and one small search.** The first script writes the file that the second one reads:

```bash
cd s3_logs
python five_guests.py stand-in.jsonl
python ask.py stand-in.jsonl show=chat,guest,message,outcome,ms
python ask.py stand-in.jsonl "ms>800" show=time,chat,message,ms   # not in the video
python guess.py              # can a thief find the address behind a code?
cd ..
```

**Where the words of the guest get out.**

```bash
cd s1_records
python guest_words.py        # seven settings
python one_request.py        # the words of one single request
cd ..

cd s9_plugins
python two_local.py          # LoggingPlugin: 69 lines for one answer
cd ..

cd s1_records
python error_text.py         # one careless error text
cd ..

cd s5_private
python in_the_spans.py       # clean the spans: 11 times, then 0
cd ..
```

**The filter is only the second wall.**

```bash
cd s5_private
python compare.py            # ten lines, two filters
python where.py              # where do you put the filter?
python filter_and_json.py    # clean first, then make the JSON
cd ..
```

**The query for the Logs Explorer.** We did not run it. Its form comes from the documentation. Change the time and the name of your service:

```text
resource.type = "cloud_run_revision"
resource.labels.service_name = "staydesk"
timestamp >= "2027-01-05T15:00:00Z"
severity >= WARNING
jsonPayload.tool = "check_rooms"
jsonPayload.ms > 1000
```

### 3. Numbers and alerts

**Our own counter.**

```bash
cd s13_own_number
python own_number.py         # ADK counts, and we count, too
cd ..
```

**One evening in numbers.** Run `evening.py` first. It writes the file that the others read.

```bash
cd s6_numbers
python evening.py            # makes up 2,000 chats
python labels.py             # every label makes more rows
python by_hour.py            # one evening, hour by hour
python which.py              # which tool, and in which hotel?
python which.py time         # the bad tool, in steps of ten minutes
cd ..
```

**A goal, and alerts.**

```bash
cd s7_promise
python budget.py 99.5 30     # what does each goal allow in 30 days?
python week.py               # seven evenings, three alerts
python one_evening.py        # when does each alert ring?
python many_evenings.py      # 20 other evenings
python simple.py             # the simplest alert that works
python how_long.py           # at night, one guest is twenty percent
cd ..
```

The rule for a good answer, and the three alerts, are in `alerts.py`.

### 4. Is the answer good?

**Rules, a sample, thumbs and a judge.**

```bash
cd s8_quality
python check.py              # what do the rules find?
python sample.py             # what can a small sample tell us?
python sample.py show        # the four chats that the rules found in it
python thumbs.py             # a signpost, not a measure
python judge.py              # how far can we trust a judge?
cd ..
```

**Every event in one table.** The BigQuery plugin is real here, but nothing leaves your laptop.

```bash
cd s9_plugins
python rows.py               # one answer, 14 rows
python to_bigquery.py        # where does her address still stand?
cd ..
```

**The phone rings at 23:20.** Do not open `night.py` and `test_night.py` yet. The answer is inside.

```bash
cd s10_night
python night.py              # writes the log of the night
python ask.py generated.jsonl severity=ERROR by=ten
python ask.py generated.jsonl severity=ERROR by=tool,hotel
python ask.py generated.jsonl tool=booking by=hotel,outcome
python ask.py generated.jsonl tool=booking severity=ERROR by=error
python ask.py generated.jsonl service!=agent message!=answer show=minute,message
```

Now the same night with a real database. The server from part 1 must run (`bash pg.sh start` in the folder `lesson_10_seeing`). You are still in `s10_night`:

```bash
python lock.py               # one long transaction, or 30 short ones
python who_blocks.py         # who holds the lock, and how do we stop it?
cd ..
```

The page for a bad night is `s10_night/runbook.md`. In this lesson, `LOG` is `generated.jsonl`. You can type the query of step 3 here:

```bash
psql -h 127.0.0.1 -p 55830 -U owner -d staydesk
```

If nobody waits, you get no rows. Leave with `\q`.

## The tests

There are 107 small tests. They need no key and no PostgreSQL. They take about one minute. Many folders have files with the same name, so each folder is tested alone:

```bash
for folder in s1_records s2_tree s3_logs s4_follow s5_private s6_numbers \
              s7_promise s8_quality s9_plugins s10_night s11_export \
              s13_own_number; do
  (cd $folder && python -m pytest -q)
done
```

The test that found the hole in our filter is in `s5_private/test_hide.py`: a card number with a date behind it.

## Try it yourself

1. **A rule for the dogs.** Open `s8_quality/rules.py`. Write a function: the word "dog" is in the answer, but not in the question. The function gives back `True` if the chat is fine. Add it to `RULES`, and run `python check.py`. In the row `wrong facts`, both numbers must be 19. Which invented fact would your rule miss?

   <details>
   <summary>One solution</summary>

   Write this above `RULES`:

   ```python
   def no_new_dog(chat):
       """Did the answer bring up a dog that nobody asked for?"""
       asked, said = chat["question"].lower(), chat["answer"].lower()
       return "dog" not in said or "dog" in asked
   ```

   And this into `RULES`:

   ```python
       "no new dog": no_new_dog,
   ```

   It finds all 19. But it does not see "The pool is open", or a dog in a Hindi answer.

   Now one test in `test_quality.py` fails. It says that our rules do not see the dogs, and this is no longer true. In the line with "Dogs are welcome", change `[]` into `["no new dog"]`.

   </details>

2. **Play the night with a friend.** In `s10_night`, run `python night.py`. Give your friend only `generated.jsonl`, `ask.py` and the four questions: Since when? What is broken, and what is not? Which error? Who else was there? The first lines of `ask.py` show how to ask.
3. **Your own numbers for a judge.** In `s8_quality/judge.py`, change the four rows with numbers near the end of the file. The first number says how many answers are wrong. The second says how many of them the judge finds. The third is for false alarms. `0.01` means one of 100.
4. **A runbook for your most important tool.** Take `s10_night/runbook.md` as an example. Then let somebody else try it, while you say nothing.

## Use it in Google Cloud

We did not run this part. It follows the documentation of December 2026. It can cost a little. In December 2026, the first 50 GiB of logs and the first 2.5 million spans of each month are free.

**Send the evidence from your own server.** Copy `s11_export/to_cloud.py` next to your server. Call it once, before the first answer:

```python
from to_cloud import start

start("my-project")  # the ID of your project
```

- Your project needs the Telemetry API.
- The service account of your server needs two roles: Cloud Telemetry Writer, and Service Usage Consumer.
- When the server ends, somebody must send the last pack. The function `life` in `s11_export/web_end.py` shows it for the traces.
- With `adk web`, `adk api_server` and `adk deploy`, you do not need this file. They have the option `--otel_to_cloud`.
- Read more: [Telemetry API](https://docs.cloud.google.com/stackdriver/docs/reference/telemetry/overview).

**The log lines.** Copy `s3_logs/as_json.py` and `s3_logs/logbook.py`. Call `as_json.start()` at the beginning, and give the plugin to your app: `App(..., plugins=[Logbook()])`. The plugin writes the fields `tool` and `ms`. Then set two variables:

- `GOOGLE_CLOUD_PROJECT` is the ID of your project. Then the line finds its trace.
- `GUEST_KEY` is a long random password from Secret Manager. Without it, the script takes a key that everybody can read here. Your real server must refuse to start without its own key.

Start the web server from Python with `uvicorn.run(app, log_config=None)`. Then its lines are JSON, too.

**The table.** The settings for the BigQuery plugin are in `s9_plugins/to_bigquery.py`, under `SETTINGS`. The function `clean` also needs `s5_private/hide.py`. In `questions.sql`, write your own project and dataset. Read more: [BigQuery Agent Analytics](https://adk.dev/integrations/bigquery-agent-analytics/).

## Clean up

On your laptop, nothing costs money. Stop the server, and delete what the scripts made. Run this in the folder `lesson_10_seeing`:

```bash
bash pg.sh stop
rm -rf pgdata s4_follow/seen
rm -f s3_logs/stand-in.jsonl s6_numbers/evening.jsonl s10_night/generated.jsonl
find . -path ./.venv -prune -o \( -name .pytest_cache -o -name __pycache__ \) -prune -exec rm -rf {} +
```

Git ignores all these files.

Did you try the part with Google Cloud? Then stop your server, and take the plugin out. Did you make a dataset only for this lesson? Delete it, with all its tables. Write your own project and dataset. The command asks you before it deletes:

```bash
bq rm -r -d my-project:staydesk
```

## About the stand-in model

No script here uses Gemini. A small piece of code plays the model. It is in `robot.py`. It waits a little, and then it says what we wrote before. So it costs nothing, and it needs no internet.

- In `tree.py`, it waits as long as Gemini did in one real run. In the question about the dog, two times are our guess: 0.4 seconds for the search, and 4.5 seconds for the reader. In all other scripts it is faster. So do not compare those times with Gemini.
- Its tokens are not real ones. Four letters count as one token.
- ADK writes `gcp.gemini` as the provider. This is wrong here. ADK guesses it.

## What is made up

- **The evening, the week and the 20 other evenings** (`s6_numbers`, `s7_promise`), the 2,000 answers (`s8_quality`) and the night (`s10_night`) come from a script. We put the problems in ourselves.
- **The habits of the guests** in `thumbs.py`: 2 of 100 happy guests press a button, and 25 of 100 unhappy guests.
- **The 120,000 answers in a month** in `budget.py` and `week.py`.
- `judge.py` only calculates. There is no judge in it.
- The card numbers are public test numbers. The addresses are invented.

## Good to know

- The folder is called `s7_promise`, and some words in the code say "promise". An SLO is a goal of our own team. It is not a promise to the guests.
- Our small search `ask.py` is not the Logs Explorer. If a line does not have the field, `!=` is true here. In the Logs Explorer it is false.
- `follow.py` shows a span at its start. A log line of the agent stands at its end.
- An older FastAPI does not read the header `traceparent` by itself. You need version 0.142 or newer.
- `rows.py` and `to_bigquery.py` replace inner functions of the BigQuery plugin, so that nothing leaves your laptop. With another version of ADK, they can break. So keep the version in `requirements.txt`.
- The scripts use the ports 55830 to 55832, 55840, 55841 and 18943, only on your own laptop.
- We ran everything on a Mac with PostgreSQL 17.12. The Linux commands are not tested.

## If something does not work

- **`connection refused`, port 55830.** The server does not run. Type `bash pg.sh start`.
- **`initdb: command not found`.** Type the line with `export PATH` again. Each new terminal needs it.
- **The server does not start.** Read the end of two files: `pgdata/db.json` and `pgdata/server.log`. Do you see `Address already in use`? Then another program uses port 55830. Do you see `log_destination`? Then your PostgreSQL is older than version 15.
- **`follow.py` shows only its first line, or only lines with `postgres`.** The reference is wrong or old. Take the one from your last run of `guests.py`.
- **`No such file or directory: 'evening.jsonl'`.** Run `python evening.py` first. For `generated.jsonl`, run `python night.py`. For `stand-in.jsonl`, run `python five_guests.py stand-in.jsonl`.
- **`No module named 'opentelemetry.proto'`, `No module named 'google.api_core'`, or `The 'pyarrow' package is required`.** ADK is installed without its extra parts. Type `pip install -r requirements.txt` again.
- **`address already in use`.** Another copy of the script still runs. Wait a moment, or stop it with Ctrl+C.
