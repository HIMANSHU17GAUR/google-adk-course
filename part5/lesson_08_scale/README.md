# Part 5, video 8: Many guests at once

In this video we test StayDesk with a crowd, handle a model that says no, move slow work into a queue, and share the database and the model fairly.

Watch the video: https://youtu.be/8eZI_y0YlEg

StayDesk is the assistant of two small hotels. The hotels, the guests, the bookings and the holiday sale are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`s1_load`](s1_load) | StayDesk with a crowd: a load test, Little's law, one worker or two | Nothing |
| [`s2_retry`](s2_retry) | Error 429: how to try again, a retry budget, and a second model | Nothing |
| [`s3_breaker`](s3_breaker) | A circuit breaker for a model that is ill | Nothing |
| [`s4_line`](s4_line) | A waiting line with an end | Nothing |
| [`s5_jobs`](s5_jobs) | A work queue in PostgreSQL, and a worker that is killed | PostgreSQL |
| [`s5_later`](s5_later) | An agent without a chat, and a result that comes later | Nothing. `queues.sh` is only to read |
| [`s6_pool`](s6_pool) | Many copies, and one door to the database | PostgreSQL |
| [`s7_hot_row`](s7_hot_row) | One row that 50 bookings want to change | PostgreSQL |
| [`s8_fair`](s8_fair) | One noisy guest, two hotels, and a cache that is too old | Nothing. `shared.py` needs PostgreSQL |
| [`s9_plan`](s9_plan) | A calculator for a big day | Nothing |

- "Nothing" means: no account, no key and no cost. You only need Python and the libraries.
- "PostgreSQL" is a free database program. You install it on your laptop. It needs no account and no key.

This lesson does not need Gemini, and it does not need Google Cloud.

## Set up

### Python

You need Python 3.11 or newer. The video uses Python 3.12. Open a terminal in this folder (`lesson_08_scale`). You do not need your `.env` file here.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**You have Windows?** Use WSL. This is a Linux terminal inside Windows. Then follow the Linux commands.

### PostgreSQL

The video uses version 17. Did you install it for lesson 6 or 7? Then you only need the line with `export`.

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

Then start our own small server:

```bash
bash pg.sh start
```

You see `accepting connections`. The first time, it makes a new, empty server in the folder `pgdata`. Only your laptop can reach it, on port 55808. It has no password. Never do this on a real server.

This server takes only 20 connections. We want to see what happens when the door is full.

After a restart of your laptop, start the server again with the same command.

### Each new terminal

Activate Python again, and type the line with `export` again.

On a Mac, also type this, once in each terminal. The first terminal needs it, too. Then the terminal ignores the words after `#`, and you can paste the commands below:

```bash
setopt interactive_comments
```

## The commands, in the order of the video

Each block starts in the folder `lesson_08_scale`. Your times will be different from the video. Compare only the rows of one table. Many scripts need half a minute or more, because they really wait.

### 1. What breaks first?

You need two terminals here. Both stay in the folder `s1_load` until the plan for the sale. In **terminal 1**, start StayDesk with the stand-in model:

```bash
cd s1_load
bash start.sh 1              # one worker, port 8088. It prints nothing at first
```

In **terminal 2**, bring the guests:

```bash
cd s1_load
python little.py             # guests inside, calculated and counted. One minute
python load.py 1 5 20 50 100 # from 1 guest to 100
python shapes.py ramp        # the guests come slowly
python shapes.py spike       # 5 guests, then 100, then 5
```

- During the test, terminal 1 prints `Skipping missing token usage metadata` many times. This is normal. The stand-in model counts no tokens.
- `python shapes.py steady` sends 20 guests all the time. It is not in the video.
- You can also open http://localhost:8088 and write a message. The stand-in always gives the same answer.
- `load.py` talks only to your own laptop. Never send a load test to a server of other people.

**The dead server.** Stop StayDesk in terminal 1 with Ctrl+C. Then, in terminal 2:

```bash
python load.py 20 100        # very fast, and everything is an error
```

**One worker or two?** Terminal 1 must still be free. This script starts and stops the server four times:

```bash
python workers.py            # one or two minutes
```

**How fast is our own code?** Start StayDesk in terminal 1 with a model that needs no time:

```bash
WAIT=0 bash start.sh 1
```

Then, in terminal 2:

```bash
python load.py 100
cd ..
```

Stop the server with Ctrl+C, and go back with `cd ..` in terminal 1, too. From now on, one terminal is enough.

**The plan for the sale.**

```bash
cd s9_plan
python plan.py               # five moments of the day
cd ..
```

### 2. The model says no

**Try again, but how?**

```bash
cd s2_retry
python retry.py              # six plans. One minute
python waves.py              # when do the calls arrive?
cd ..
```

**What the libraries do for you.**

```bash
cd s2_retry
python real_client.py        # how often does ADK try again?
python try_plans.py          # one plan for the chat, one for the night
python too_late.py           # the server never answers
python layers.py             # one question, 27 calls
python options.py            # the settings of all helpers. Only the table is in the video
cd ..
```

The two plans are in `two_plans.py`.

**A retry budget and a breaker.**

```bash
cd s2_retry
python budget.py
cd ..

cd s3_breaker
python outage.py             # the model is ill for 15 seconds
cd ..
```

The breaker is in `breaker.py`. It is a small plugin for ADK.

**A line with an end.**

```bash
cd s4_line
python try_line.py           # no line, an endless line, 20 chairs. One minute
python -m pytest -q          # the same line in a web server: it answers 503
cd ..
```

The line is in `line.py`, and the web server is in `door.py`.

**A second model.**

```bash
cd s2_retry
python fallback.py
cd ..
```

ADK prints a warning with the word `EXPERIMENTAL`. This is right: the `FallbackModel` can still change.

### 3. Work that takes long

**A queue in PostgreSQL.**

```bash
cd s5_jobs
python takers.py             # four workers, three ways to take a job
python story.py              # we kill a worker. And one job can never work
cd ..
```

The three tables are in `jobs.sql`. The five steps of a job are in `jobs.py`.

**An agent without a chat, and a result that comes later.**

```bash
cd s5_later
python door.py               # we play Pub/Sub. One message comes twice
python later.py              # an offer for 40 guests
cd ..
```

**The settings for Cloud Tasks and Pub/Sub.** They are in `s5_later/queues.sh`. This file is only to read. We never ran it. We checked the options in the help of `gcloud`.

Do you want to try it in your own project? It needs Google Cloud, and it can cost a little.

1. Choose your project. Write your own ID here: `gcloud config set project YOUR_PROJECT_ID`
2. Turn on both services: `gcloud services enable pubsub.googleapis.com cloudtasks.googleapis.com`
3. Open `queues.sh`, and write your own project number into line 25. This command shows it: `gcloud projects describe YOUR_PROJECT_ID --format="value(projectNumber)"`
4. Run `bash s5_later/queues.sh`.
5. Do not forget "Clean up" below.

### 4. The database and fairness

**One door for all copies.**

```bash
cd s6_pool
python copies.py             # 1, 2 and 3 copies of StayDesk
python pool.py               # 60 guests at once
python price.py              # what does a new connection cost? Not in the video
cd ..
```

**One row that everybody wants.**

```bash
cd s7_hot_row
python hot_row.py            # where does the transaction end?
cd ..
```

**A cache that is too old, and a fair place for every guest.**

```bash
cd s8_fair
python stampede.py           # 100 reads, or one
python noisy.py              # one guest sends 200 messages
python shared.py             # one limit for all copies. It needs PostgreSQL
python two_hotels.py         # 200 guests of Garden. What does Seaview feel?
cd ..
```

**And if it is much more?**

```bash
cd s9_plan
python plan.py 6000          # 6,000 messages in one minute
cd ..
```

## The tests

There are 36 small tests. They need PostgreSQL, and no key. They take less than one minute. Many folders have files with the same name, so each folder is tested alone:

```bash
for folder in s1_load s2_retry s3_breaker s4_line s5_jobs \
              s6_pool s7_hot_row s8_fair s9_plan; do
  (cd $folder && python -m pytest -q)
done
```

## Try it yourself

1. In `s6_pool/copies.py`, make the pool smaller: 3, and not 10. Do 5 copies fit? And 6?

   - Line 21: `min_size=3, max_size=3`
   - Line 43: `for copies in (5, 6):`
   - Line 46: `copies * 3`

   Calculate first. PostgreSQL has 20 places, and keeps 3 of them for the owner.
2. In `s7_hot_row/hot_row.py`, line 22, let the e-mail take 0.2 seconds. How long do 50 bookings need now? Calculate first, and then run it.
3. In `s8_fair/two_hotels.py`, line 57, give each hotel 9 of the 10 places: `limits = {"none": 1000, "9 of 10 places": 9}`. Who waits now?
4. Put the numbers of your own agent into `s9_plan/plan.py`, lines 11 to 21. Then run it with your own messages in one minute, for example `python plan.py 500`.

Some headings are fixed text. So `copies.py` still says "a pool of 10", and `plan.py` still says "5 s an answer". And after your changes in `plan.py`, some tests in `s9_plan` fail, because they check our numbers.

## Clean up

Nothing runs in the cloud, so nothing goes on costing money.

Stop the server on your laptop, and delete what the scripts made. Run this in the folder `lesson_08_scale`:

```bash
bash pg.sh stop
rm -rf pgdata
find . -path ./.venv -prune -o \( -name .pytest_cache -o -name __pycache__ \) -prune -exec rm -rf {} +
```

Git ignores all these files. The databases of `s1_load` are in the temporary folder of your laptop. They are small, and your system deletes them later.

**Only if you ran `queues.sh` in your own project**, delete the queues and the topics there:

```bash
gcloud pubsub subscriptions delete letters dead-letters
gcloud pubsub topics delete booking-confirmed dead-letters
gcloud tasks queues delete letters --location=us-central1
```

After that, you must wait three days before you can make a queue with the same name again.

## About the stand-in model

No script here talks to Gemini. A stand-in plays the model. It is a small piece of code, and it says only what we wrote before. So a big crowd costs nothing.

- `s1_load/robot.py` waits about 3 seconds for an answer, like the real model did for this question. The rest is real: the server, ADK, the tools and the saved chats.
- `s2_retry/small_model.py` has 10 places. When all are taken, it answers with error 429. The real model has no fixed number of places. Its free room changes all the time.
- In `retry.py` and `waves.py`, all times are five times shorter than in real life.
- `real_client.py`, `try_plans.py`, `too_late.py` and `layers.py` use the real Gemini class of ADK. But they talk to a small server on your laptop. The key is the text `not-a-key`.
- In `s8_fair`, an answer takes only 0.5 seconds. In `stampede.py`, the database is played, too.
- `door.py` in `s5_later` plays Pub/Sub. There is no real Pub/Sub, and no real sign-in.

So these tests show how our own code works with a crowd. They do not show how many guests Gemini or Google Cloud can take.

## Good to know

- Everything runs on one laptop: the guests, the server and the database. In real life, the network needs time, too.
- We tested with 100 guests at most, and with two workers at most.
- The plan in `s9_plan` uses numbers from our tests, and invented messages. The limits of Google can change. Look at the current page for [Standard PayGo](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/standard-paygo) before you plan.
- `budget.py` counts since the start of the program. For real life, count only the last minutes.
- The breaker, the line, the queue and the limits are small tests next to StayDesk. They are not a part of it.
- The breaker, the line and the buckets in memory belong to one copy. Five copies have five of them. `shared.py` shows a bucket for all copies.
- `s1_load` makes new, empty databases at each start. The chats and bookings from before are gone.
- `s1_load` already has the repairs from the earlier videos. A ticket always has the last words of the chat, and the page tells the guest when the server says no (video 3). The help pages of the server are closed (video 5).
- Do not use this StayDesk for real guests.
- We ran everything on a Mac with PostgreSQL 17.12, except `queues.sh`. The Linux commands are not tested.

## If something does not work

- **`no matches found`, or `load.py` says `invalid literal for int()`.** You have a Mac, and it reads the words after `#`. Type `setopt interactive_comments`, and try again.
- **`connection refused`, port 55808.** The database does not run. Type `bash pg.sh start`.
- **`initdb: command not found`.** Type the line with `export PATH` again. Each new terminal needs it.
- **The database does not start.** Read the end of the file `pgdata/server.log`. Perhaps another program uses the port.
- **`load.py` shows `0.0 s` and only errors.** StayDesk does not run in terminal 1. This is the dead server from the video. After `bash start.sh 1`, wait some seconds.
- **`address already in use`, port 8088.** StayDesk still runs in another terminal. Stop it there with Ctrl+C.
- **`Please stop the server in window 1 first.`** `workers.py` starts the server by itself. So stop yours with Ctrl+C.
- **`pool.py` shows more than 17 answers in the first row.** Your laptop is busy, so the guests do not come at the same moment. Run it again.
- **The error text in `pool.py` is different.** You have an older version of PostgreSQL. It uses other words.
