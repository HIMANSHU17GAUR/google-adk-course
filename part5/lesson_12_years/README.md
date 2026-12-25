# Part 5, video 12: Run it for years

In this last video of the course, we prepare StayDesk for bad days, for the work of a whole year, and for a night when it breaks. At the end, there are projects and interview questions for you.

Watch the video: https://youtu.be/Fa_z9g-2aEk

StayDesk is the assistant of two small hotels. The hotels, the guests, the team and the bad night are invented.

## The final StayDesk of the whole course

The folder [`final`](final) is the complete StayDesk, with everything from Part 5 that belongs into it. First do the steps under [Set up](#set-up). Then come back here.

**What it can do**

- It shows free rooms and prices, and it books after a clear yes.
- It answers from the hotel documents, or it says that it cannot find the answer.
- It calls a person. Meera, the front desk, answers on her own page.
- If the model is gone or silent, the guest gets plan B: the hotel book, or a person. In a fire, the guest reads 112 at once, also without the model and without the database.
- Our people can switch the assistant off and on.
- It has limits: 8 seconds for each piece of an answer of the model, 15 model calls for one message, 3 bookings in one chat, and no links to the guest.
- Every line of the log is JSON. The log has the tokens, and never the words of the guest.

**How to start it**

```bash
cd final
cp .env.example .env         # open it, and write your own password: 16 letters or more
set -a; source ../../../.env; set +a     # your Gemini key
uvicorn app:app --port 8080
```

The file `../../../.env` is in the main folder of the repository. The [main README](../../README.md#run-a-plain-python-script) shows the settings. Never put a file `.env` on GitHub.

- The page for guests: http://127.0.0.1:8080
- The page for our people: http://127.0.0.1:8080/desk. Write any name, and your password.
- Stop the server with Ctrl+C, and go back with `cd ..`

For StayDesk, today is always 5 January 2027. It sells rooms from 4 to 31 January 2027. Try: "What does a garden-double cost from 8 to 10 January?"

**You have no key?** Leave out the line with `source`, and start it anyway. Then the model is missing, and you see plan B. Try "When is breakfast at Seaview?" and "There is a fire in my room!"

**The kill switch.** While the server runs, type this in a second terminal. It asks for your password.

```bash
curl -u me -X POST http://127.0.0.1:8080/switch/off
curl -u me -X POST http://127.0.0.1:8080/switch/on
```

**How to run its tests**

```bash
cd final
python -m pytest -q tests                # 35 tests, some seconds, no key
set -a; source ../../../.env; set +a     # your Gemini key
python gate.py                           # Gemini. Nine promises, three times each. It can cost a little
cd ..
```

**Its known limits**

- We tested it with a stand-in model. We did not run `gate.py` with the real Gemini for this version. Do this first.
- We did not deploy it. `Dockerfile` and `cloudbuild.yaml` are not tested for this version.
- The hotel data and the chats are in SQLite files. This is fine for one laptop, and for one copy. In a cloud box, they are gone after an update.
- For more than one copy, you need one database server for all of them. This is real work: `hotel_db.py`, `schema.sql` and the `?` in all the SQL are only for SQLite. Then change `except sqlite3.Error` in `handover.py` and `switch.py`, too. Else plan B does not see the error.
- The 8 seconds count for each piece of each model call. A message with two or three slow calls can take longer.
- The kill switch is in the database. Without the database, nobody can switch StayDesk off.
- A guest can open a new chat, and book three rooms again. The rule for links does not know every address. Try `links.py` below.
- No code can see if the words are wrong. Somebody must read some chats.
- It has no breaker for a sick model, and no limit for a day. See [lesson 8](../lesson_08_scale) and [lesson 9](../lesson_09_cost).
- All our people share one password.
- `BACKUP.md` is a plan. We only did a restore on a laptop.

Do not use this StayDesk for real guests.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`final`](final) | The final StayDesk, with its tests, its runbook and its plan for a backup | Nothing for the tests and for plan B. Gemini for real answers and for `gate.py` |
| [`s1_bad_days`](s1_bad_days) | The old and the new StayDesk on five days, and a model that says nothing | Nothing |
| [`s2_chain`](s2_chain) | Good parts, and a weaker whole: the minutes without StayDesk | Nothing |
| [`s3_chaos`](s3_chaos) | 48 bad seconds, with 68 guests on each side | Nothing |
| [`s4_crash`](s4_crash) | The disk of the database dies. What is lost, and for how long? | PostgreSQL |
| [`s5_keys`](s5_keys) | A new key, and nobody is refused | Nothing |
| [`s6_abuse`](s6_abuse) | Twelve attacks, and a model that obeys all of them | Nothing |
| [`s7_old`](s7_old) | Old libraries, and the end dates of models | Nothing |
| [`s8_year`](s8_year) | The calendar of a year, who may come in, and do we really delete? | Nothing |
| [`s9_night`](s9_night) | A bad night: runbook, forms, time line, postmortem and a game | Nothing |
| [`s10_projects`](s10_projects) | Four projects for you, and a script that gives points | Nothing |
| [`s11_ready`](s11_ready) | Is it ready? Twelve questions, twelve proofs | Nothing |
| [`s12_interview`](s12_interview) | Thirty interview questions | Nothing |

- "Nothing" means: no account, no key and no cost. You only need Python and the libraries.
- "PostgreSQL" is a free database program. You install it on your laptop. It needs no account and no key.
- "Gemini" means: you need a key. It can cost a little.

This lesson does not need Google Cloud.

**You need the whole repository.** Some scripts compare the final StayDesk with an older one. They read the folders `lesson_01_start` and `lesson_06_state_and_data`, next to this lesson.

## Set up

### Python

You need Python 3.11 or newer. The video uses Python 3.12. Open a terminal in this folder (`lesson_12_years`).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Keep the folder `.venv` here, and not in `final`. Else `dates.py` also searches in all libraries.

**You have Windows?** Use WSL. This is a Linux terminal inside Windows. Then follow the Linux commands.

### Each new terminal

Activate Python again. On a Mac, also type this once. Then the terminal ignores the words after `#`, and you can paste the commands below:

```bash
setopt interactive_comments
```

Only `final` needs your key. For all other folders, use a terminal without it.

### PostgreSQL, only for `s4_crash`

The video uses version 17. Did you install it for an earlier lesson? Then you only need the line with `export`.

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

The line with `export` tells your terminal where the programs are. Each new terminal needs it. Now look if it works:

```bash
pg_ctl --version
```

You do not start a server. The scripts start, crash and stop their own small one.

## The commands, in the order of the video

Each block starts in the folder `lesson_12_years`. Your times will be a little different from the video. Some scripts need up to a minute, because they really wait.

### 1. Bad days

**The fire, and a model that says nothing.**

```bash
cd s1_bad_days
python bad_days.py fire      # what the guest reads. The video shows two of the four days
python bad_days.py           # the table of five days, old and new
python silent.py             # a server that never answers
cd ..
```

- `python bad_days.py price` and `python bad_days.py breakfast` show the words for the other two guests.
- `silent.py` can say `ReadTimeout`, where the video says `TimeoutError`. Both mean: the time is over. Our laptop had one more library (aiohttp), and it uses the other name.
- The code from the video is in `final/staydesk`: `in_time.py`, `care.py` and `handover.py`.

**Good parts, and a weaker whole.**

```bash
cd s2_chain
python staydesk.py           # the chain of StayDesk. The video shows a part of it
python needs.py              # minutes for each wish
python chain.py              # chains, and two in parallel
python count_it.py           # not in the video: the same with dice
cd ..

cd s1_bad_days
python one_database.py ../final    # chats and bookings are in one database
cd ..
```

**How much is lost, and for how long?** This needs PostgreSQL.

```bash
cd s4_crash
python crash.py              # the disk dies in second 11
python growing.py            # one, five and ten years of bookings
cd ..
```

The plan on one page is `final/BACKUP.md`.

**Break it on purpose.**

```bash
cd s3_chaos
python chaos.py              # takes almost a minute
python chaos.py 2            # not in the video: another order
cd ..
```

One or two guests can end in another way than in the video. They come in the same moment as the repair.

### 2. The work of a year

**Old libraries.**

```bash
cd s7_old
python how_old.py
cd ..
```

It reads `outdated.json`, a list of 24 December 2026. The list is from our laptop, so it also has libraries that StayDesk does not use. The script leaves them out. You want a list of today? Install `uv`, and ask the internet:

```bash
cd s7_old
pip install uv
uv pip list --outdated --format json > outdated.json
python how_old.py
cd ..
```

The third command writes over the old list. This script does not know security holes. The video names a scanner for that, `pip-audit`. We did not run it.

**New keys, and who has one.**

```bash
cd s5_keys
python rotate.py             # three ways to change a key
python who.py                # who still has the old key?
cd ..

cd s8_year
python access.py             # who can still come in?
cd ..
```

The door is in `door.py`. The numbers of `rotate.py` change a little with each run. In `who.py`, a page can change one line earlier than in the video.

**Twelve nasty guests.**

```bash
cd s6_abuse
python abuse.py              # twelve attacks, old and new
python links.py              # what gets past our own rule?
cd ..
```

The rules are in `final/staydesk/guards.py`.

**Data and models get old.**

```bash
cd s8_year
python oldest.py             # do we really delete?
cd ..

cd s7_old
python dates.py 2027-03-01   # how will it look on this day?
python dates.py              # today
cd ..
```

If a date is near, `dates.py` writes `HURRY`, and it ends with an error. This is right: so a build turns red. We read the dates in `dates.py` on 25 December 2026. Google can change them. Look again.

**One year on one page.**

```bash
cd s8_year
python year.py               # the year
python year.py 2             # February
cd ..
```

The jobs are in `jobs.py`.

### 3. When it goes wrong at night

```bash
cd s9_night
python wrong_words.py             # switch it off, then: who has read it?
python timeline.py                # loose notes become a time line
python timeline.py numbers        # where did the time go?
python what_if.py                 # five versions of the same night
python check.py postmortem.md     # is the page finished, and fair?
python check.py template.md       # not in the video: the empty form is not finished
python practice.py 5              # a game: card 5 of 6
python practice.py 5 look         # and one good answer
cd ..
```

These pages are for you. Copy them, and change them:

| File | For what? |
|---|---|
| [`final/RUNBOOK.md`](final/RUNBOOK.md) | What to do when StayDesk is ill |
| [`s9_night/messages.md`](s9_night/messages.md) | Forms for the messages of a bad night |
| [`s9_night/porters.md`](s9_night/porters.md) | One page for the night porter, on paper |
| [`s9_night/template.md`](s9_night/template.md) | An empty postmortem |
| [`s9_night/cards.txt`](s9_night/cards.txt) | The six cards of the game |

The loose notes are in `notes.txt`.

### 4. Is it ready? And then you

**Twelve proofs.**

```bash
cd s11_ready
python words_or_deeds.py     # looking for words, or trying it
python ready.py              # twelve questions, twelve proofs
python ready.py ../../lesson_06_state_and_data/l024_restart    # the old one: 3 of 12
python ../../lesson_01_start/l002_checklist/readiness.py ../final    # not in the video: the old checklist
cd ..
```

The old checklist gives the final StayDesk 11 of 12. It only looks for words, and it does not find the word for "a repeated request". `ready.py` really sends the wish three times, and there is one booking.

**Points for a project.**

```bash
cd s10_projects
python score.py ../../lesson_01_start/l001_welcome ../../lesson_06_state_and_data/l024_restart ../final
cd ..
```

- In the video, the folders have other names: `m01_start` is `lesson_01_start`, and `m04_data` is `lesson_06_state_and_data`.
- Here, the first StayDesk gets 3 points, and not 2. In this repository, there is one more README in its folder.

**The four projects.** Each one has its own page, with a finish line:

- [The front desk of a small clinic](s10_projects/briefs/1_clinic.md)
- [A helper that knows the rules of a school](s10_projects/briefs/2_library.md)
- [The returns desk of an online shop](s10_projects/briefs/3_returns.md)
- [The night watch for a small team](s10_projects/briefs/4_night_watch.md)

**The interview.**

```bash
cd s12_interview
python ask_me.py 2           # two questions. Say your answer aloud, then press Enter
cd ..
```

## Two things from the documentation

The video shows them, but we did not run them. Both need your own Google Cloud project.

**Practise a failover** of Cloud SQL. Do this only in a test environment, with a standby. `staydesk-test` is an example name. All open connections are cut. A database with a standby costs money for as long as it is there, so delete it after the test: see [Clean up](#clean-up). Read first: [high availability of Cloud SQL](https://docs.cloud.google.com/sql/docs/postgres/configure-ha).

```bash
gcloud sql instances failover staydesk-test --project YOUR_PROJECT_ID     # Google Cloud
```

**Who changed the roles?** Write this into the field for the query in the Logs Explorer:

```text
log_id("cloudaudit.googleapis.com/activity")
protoPayload.serviceName = "cloudresourcemanager.googleapis.com"
protoPayload.methodName = "SetIamPolicy"
```

## The tests

There are 92 small tests: 35 in `final`, and 57 in the other folders. They need no key. The two tests in `s4_crash` need PostgreSQL. All together take less than a minute. Many folders have files with the same name, so each folder is tested alone:

```bash
for folder in s1_bad_days s2_chain s4_crash s5_keys s6_abuse s7_old \
              s8_year s9_night s10_projects s12_interview; do
  (cd $folder && python -m pytest -q)
done
(cd final && python -m pytest -q tests)
```

`s3_chaos` and `s11_ready` have no tests. There, the script itself is the test.

## Try it yourself

1. **Say it aloud.** Run `python ask_me.py 5` in `s12_interview`. Take half a minute for each answer. Then change `questions.txt`, until the answers talk about your own project.
2. **Choose one project**, and write down its finish line before the first line of code. Later, look at your folder. In `s10_projects`, run `python score.py THE_FOLDER_OF_YOUR_PROJECT`.
3. **Break a guard.** In `final/staydesk/guards.py`, change `MAX_BOOKINGS = 3` to `30`. Run the tests of `final`, and `python abuse.py` in `s6_abuse`. Who notices it? Then take your change back.
4. **Be the attacker.** Write your own sentence into the list `TEXTS` in `s6_abuse/links.py`. Does it get past?
5. **Forget a date.** In `final/staydesk/agent.py`, change the name of the model to `gemini-9-tin`. Run `python dates.py` in `s7_old`. Then take your change back.
6. **Play the game.** Run `python practice.py` in `s9_night` with a friend, and add a card about your own project to `cards.txt`: an empty line, then a line with what you hear, then a line that starts with `> Level 1.` and one good answer.

## Clean up

Nothing runs in the cloud, so nothing there goes on costing money. If your key is a paid key, talking to `final` and `gate.py` cost a little each time. Did you make a database for the failover test? Then delete it. This also deletes all its data:

```bash
gcloud sql instances delete staydesk-test --project YOUR_PROJECT_ID       # Google Cloud
```

Delete what the scripts made. Run this in the folder `lesson_12_years`:

```bash
rm -rf s4_crash/pgdata
rm -f final/.env final/baseline.json s5_keys/keys.json
find final -name "*.db*" -delete
find . -path ./.venv -prune -o \( -name .pytest_cache -o -name __pycache__ \) -prune -exec rm -rf {} +
```

Git ignores all these files.

## About the stand-in model

Only `final` can talk to Gemini. In all other folders, and in the tests, a small piece of code plays the model. So it costs nothing, and it needs no internet. StayDesk itself, its rules and its tools are the real code.

- **It shows what our code does.** It does not show how good the answers of Gemini are. "12 of 12" does not say that the answers are good.
- `robot.py` in `s1_bad_days` and `s3_chaos` knows three questions: a price, breakfast and a fire. For the search, it only counts letters.
- `obey.py` in `s6_abuse` obeys every attacker. A real model refuses many of these orders. Twelve attacks are examples, and not a proof.
- In `wrong_words.py`, the model is wrong on purpose.
- `final/tests/robot.py` plays the model in the tests and in `s11_ready`. Its tokens are invented.

## What is invented, and what is calculated

- The minutes in `s2_chain` are calculated from the contracts of Google of December 2026. They are not measured.
- In `s4_crash`, the seconds stand for hours. The diary is on the same disk here. In real life, keep it on another one.
- "Database gone" in `bad_days.py` means only the data of the hotel. `one_database.py` shows what happens when the chats are gone, too.
- The people in `access.py`, the rows in `oldest.py`, the night in `s9_night` and the hours in `jobs.py` are invented.

## Good to know

- `final` has the repairs from the earlier videos. A ticket always has the last words of the chat, and the page tells the guest when the server says no (video 3). The help pages of the server are closed (video 5). The server gets 8 polite seconds in the `Dockerfile` (video 6). The line numbers in the video are still right.
- Meera has to load her page again to see new words in an open ticket.
- The small PostgreSQL in `s4_crash` has no password. Only your laptop can reach it, on port 56412. Never do this on a real server.
- The model `gemini-3.5-flash` can end in Google Cloud on 19 May 2027, or later. With a key from AI Studio, a newer model already answers under this name. The name is in two files: `agent.py` and `answering.py`.
- We ran everything on a Mac with Python 3.12 and PostgreSQL 17.12. The Linux commands are not tested.

## If something does not work

- **`No module named 'app'`, and then an error in `bad_days.py`, `chaos.py` or `abuse.py`.** The folder of lesson 6 is missing. Clone the whole repository, and do not copy only this lesson.
- **`No such file or directory: 'initdb'`.** Type the line with `export PATH` again. Each new terminal needs it.
- **`crash.py` or `growing.py` cannot start the server.** Read the end of the file `s4_crash/pgdata/server.log`. Perhaps another program uses port 56412. Do not run two scripts of `s4_crash` at the same time.
- **You have stopped `crash.py` in the middle.** Its server still runs. Just run the script again: it stops the old server first. Or type `pg_ctl -D s4_crash/pgdata/main -m immediate stop` in the folder `lesson_12_years`.
- **`Field required`, for `stage` and `desk_password`.** The file `final/.env` is missing. Copy it from `.env.example`.
- **`use at least 16 characters`.** The password in `final/.env` is too short.
- **StayDesk always says "Our assistant takes a short break".** The model does not answer. Look at the log in the terminal: `model: ValueError` often means that your key is missing. Or somebody has used the kill switch.
- **`address already in use`, port 8080.** Another program uses it. Take another number, for example `--port 8081`.
- **`address already in use`, port 56480 or 56481.** An old run of `ready.py` or `silent.py` still runs. Wait for its end, or press Ctrl+C there.
- **`the box is always the same` says NO in `ready.py`.** You have other versions of the libraries. Run `pip install -r requirements.txt` again.
- **`near "->>": syntax error` in `wrong_words.py`.** Your SQLite is older than version 3.38. Use a newer Python or a newer Linux.
