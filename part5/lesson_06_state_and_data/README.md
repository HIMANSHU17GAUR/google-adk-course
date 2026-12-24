# Part 5, video 6: State and data, nothing gets lost

In this video we kill the server at bad moments, look at how ADK keeps chats and data, and then make safe payments, a backup and a real restore.

Watch the video: https://youtu.be/8NetWDidbiQ

StayDesk is the assistant of two small hotels. The hotels, the guests and the bookings are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`s0_postgres`](s0_postgres) | Starts and stops a small PostgreSQL server on your laptop | PostgreSQL |
| [`s1_restart`](s1_restart) | Four places for a chat, and what is left after a kill | PostgreSQL. `services.py` needs nothing |
| [`s1_restart_more`](s1_restart_more) | The plug at five moments, going on after a crash, and ten polite seconds | Nothing |
| [`l024_restart`](l024_restart) | StayDesk after a kill: the button "Go on", and a yes that is not lost | Gemini |
| [`s2_state`](s2_state) | The events of one chat, and four kinds of notes | Nothing |
| [`s3_tables`](s3_tables) | The tables of ADK in PostgreSQL, moving chats, and connections | PostgreSQL. `old_schema.py` needs nothing |
| [`s4_two_servers`](s4_two_servers) | Two servers write in one chat, and the first start | PostgreSQL |
| [`s5_long_chats`](s5_long_chats) | How much the model has to read in a long chat | Nothing |
| [`s6_delete`](s6_delete) | Deletes old chats, and everything about one guest | PostgreSQL |
| [`s7_memory_files`](s7_memory_files) | What stays after a chat: memory and files | Nothing |
| [`s8_retries`](s8_retries) | A payment that is safe to repeat, and an outbox for letters | PostgreSQL. `pay.py` needs nothing |
| [`s9_two_writers`](s9_two_writers) | Two clerks change one number | PostgreSQL |
| [`s10_backup`](s10_backup) | Backup, restore, a replica, and back to the moment before a mistake | PostgreSQL |

- "Nothing" means: no account, no key and no cost. You only need Python and the libraries.
- "PostgreSQL" is a free database program. You install it on your laptop. It needs no account and no key.
- "Gemini" means: you need a key. It can cost a little.

This lesson does not need Google Cloud.

## Set up

### Python

You need Python 3.11 or newer. The video uses Python 3.12. Open a terminal in this folder (`lesson_06_state_and_data`).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**You have Windows?** Use WSL. This is a Linux terminal inside Windows. Then follow the Linux commands. Some scripts pull the plug with the signal `SIGKILL`, and Windows itself does not have it.

### PostgreSQL

The video uses version 17. Install it once.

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
bash s0_postgres/pg.sh start
```

You see `accepting connections`. The first time, it makes a new, empty server in the folder `s0_postgres/pgdata`. Only your laptop can reach it, on port 55606. It has no password. Never do this on a real server.

After a restart of your laptop, start the server again with the same command.

### Each new terminal

Activate Python again, and type the line with `export` again. On a Mac, also type this once. Then the terminal ignores the words after `#`:

```bash
setopt interactivecomments
```

### Gemini, only for `l024_restart`

Load your `.env` file. It is in the main folder of the repository. The [main README](../../README.md#run-a-plain-python-script) shows the settings.

```bash
set -a; source ../../.env; set +a
```

Never put the file `.env` on GitHub. Your key is inside.

## The commands, in the order of the video

Each block starts in the folder `lesson_06_state_and_data`. Your times will be different from the video. Compare only the sizes.

### 1. What is lost when a server restarts?

**What does "saved" mean?** The program starts a server, lets it talk, and kills it. Then a new server looks for the chat.

```bash
cd s1_restart
python keep_chat.py          # four places for the chat, and a kill
python how_fast.py           # how long does it take to save one line?
python buffered.py           # fast is not the same as saved
cd ..
```

The four places are in `places.py`.

**Half finished work.**

```bash
cd s1_restart_more
python moments.py            # the plug at five moments
python go_on.py              # ADK goes on after a crash. The tool starts two times
cd ..
```

**The same with StayDesk and Gemini.**

```bash
cd l024_restart
python restart.py middle     # Gemini. A kill while the tool works
python restart.py yes        # Gemini. A kill half a second after the yes
python ask_again.py 10       # Gemini. Does StayDesk ask again after a booking?
cd ..
```

- `restart.py` starts the real server, talks to it like a web page, and kills it. It also knows `memory`, `file`, `question` and `polite`.
- `ask_again.py` can play 25 guests at most. In the video, it is 30 bookings: three times 10.
- The repair is already in `staydesk/booking.py`, lines 60 and 61. Do you want to see StayDesk before the repair? Put a `#` in front of both lines, and run `ask_again.py` again. Then take the `#` away.
- The video also shows what the model gets, printed with a `before_model_callback`. This is not in the files.

**Pull the plug with your own hand.** This also needs Gemini.

```bash
cd l024_restart
cp .env.example .env         # open it, and write your own password: 16 letters or more
uvicorn app:app --port 8024
```

1. Open http://localhost:8024 in your browser. Ask: "Is a seaview-family free from 2027-01-08 to 2027-01-10?"
2. While StayDesk looks at the rooms, type this in a second terminal: `pkill -9 -f "app:app --port 8024"`
3. Start the server again with the same line `uvicorn ...`
4. Load the page again. You see "Sorry, I was interrupted. Shall I go on?" Click on "Go on".

Stop the server with Ctrl+C, and go back with `cd ..`.

**Ten polite seconds.** The program plays Cloud Run: it asks the server to stop, and pulls the plug after 10 seconds.

```bash
cd s1_restart_more
python polite.py             # takes half a minute
cd ..
```

The new option for uvicorn is in the last line of `l024_restart/Dockerfile`. We tested the option on a laptop, and not in Cloud Run.

**A plug for every day.** The function `life` in `s1_restart/keep_chat.py` is the plug. The test `test_restart.py` uses it. See "The tests" below.

### 2. How ADK keeps the chats

**Inside one chat, and the notes.**

```bash
cd s2_state
python events.py             # one question is four events
python who_sees.py           # one tool writes four notes. Who can read them?
python not_saved.py          # a note that only looks saved
cd ..
```

`events.py` prints two lines more than the video. They count the small pieces of a live answer.

**All session services in your ADK.**

```bash
cd s1_restart
python services.py
cd ..
```

**What ADK writes into PostgreSQL.**

```bash
cd s3_tables
python tables.py             # five tables
python clocks.py             # two clocks. Run tables.py first
python size.py               # 200 messages on the disk
python old_schema.py         # old tables, new tables
python move.py               # all chats from a file to PostgreSQL
cd ..

cd s2_state
python one_event.py          # one event, opened
cd ..
```

- `clocks.py` shows two times only if your laptop is not in the time zone UTC. The video shows India, 5.5 hours.
- `move.py` is a simple example. For your own chats: stop the servers first, and count the chats after the move.

**Two servers, one chat.**

```bash
cd s4_two_servers
python first_start.py        # who makes the tables?
python both.py later         # one answer is lost
python both.py lock          # the same two messages, with a lock
python shared_notes.py       # a note is not a counter
python wrong_clock.py        # one clock is five seconds late
cd ..
```

`python both.py together` sends both messages at the same moment. It is not in the video.

**Long chats and old chats.**

```bash
cd s5_long_chats
python long_chat.py          # 200 questions in one chat, five ways
python forgotten.py          # peanuts, in round thirty
cd ..

cd s6_delete
python too_old.py            # the cleaning job for the night
cd ..
```

The five ways are in `ways.py`.

### 3. Memory, files, and the right database

```bash
cd s7_memory_files
python remember.py           # Asha comes back. What does the model read?
python memory.py             # two memory services, one restart
python files.py              # an invoice, saved twice
cd ..

cd s3_tables
python connections.py        # 40 guests, and 2, 15 or 40 connections
python too_many.py           # the connection that PostgreSQL refuses
cd ..

cd s6_delete
python forget_me.py          # Asha writes: please forget me
python on_the_disk.py        # is a deleted row really gone?
cd ..
```

If the memory is down, the function `keep` in `remember.py` ends the run with an error. The video says: catch the error there. It can look like this:

```python
async def keep(callback_context):
    """After each answer: copy this chat into the memory."""
    try:
        await callback_context.add_session_to_memory()
    except Exception:
        logging.exception("The memory did not save this chat")
```

### 4. Safe retries, backup and restore

**When the bank does not answer.**

```bash
cd s8_retries
python pay.py careless       # the bank takes the money twice
python pay.py safe           # the same test, with a key
python crash.py              # a booking, its letter, and some crashes
cd ..
```

**Two clerks change one number.**

```bash
cd s9_two_writers
python lost_update.py careless    # one booking is lost in the count
python lost_update.py strict      # Arjun is stopped, and tries again
python lost_update.py one_step    # the database counts by itself
python lost_update.py lock        # Arjun waits
python isolation.py               # four stories at three levels
cd ..
```

**Backup, restore, and back in time.** Keep this order. The later scripts use the server or the file from before.

```bash
cd s10_backup
python restore_test.py       # back up, and restore beside it
python cut_file.py           # half a file looks healthy
bash replica.sh start        # a second server that copies the first one
python replica.py            # the replica copies the mistake, too
bash replica.sh stop
bash back_in_time.sh         # back to the moment before the mistake
cd ..
```

`back_in_time.sh` makes its own server in `/tmp/staydesk_time`, on port 55608. It stops this server at the end.

## The tests

There are 36 small tests. They need PostgreSQL, and no key. They take about one minute. Many folders have files with the same name, so each folder is tested alone:

```bash
for folder in s1_restart s2_state s3_tables s4_two_servers s5_long_chats \
              s6_delete s7_memory_files s8_retries s9_two_writers s10_backup; do
  (cd $folder && python -m pytest -q)
done
```

## Try it yourself

1. In `s8_retries/pay.py`, put the time into the key. Write `import time` at the top, and change the line with the key:

   ```python
   headers["Idempotency-Key"] = f"pay-{booking}-{time.time()}"
   ```

   Run `python pay.py safe`. What does the bank take now, and why? Then take your change back.
2. Run `python crash.py`. Explain its last line.
3. Restore a backup of your own database, and stop the time. Always restore into a new, empty database. You have no database of your own yet? Take `s3` from this lesson. `size.py` has filled it:

   ```bash
   MAIN=postgresql://staydesk@127.0.0.1:55606
   pg_dump --format=custom -f own.dump $MAIN/s3
   psql $MAIN/postgres -c "CREATE DATABASE own_test"
   time pg_restore --exit-on-error -d $MAIN/own_test own.dump
   psql $MAIN/s3 -c "SELECT count(*) FROM events"
   psql $MAIN/own_test -c "SELECT count(*) FROM events"
   ```

   The two numbers must be the same.
4. For each kind of data, write down how much may be lost (RPO), and how long the repair may take (RTO).

## Clean up

Nothing runs in the cloud, so nothing there goes on costing money. If your key is a paid key, the commands with `# Gemini` cost a little each time.

Stop the servers on your laptop, and delete what the scripts made. Run this in the folder `lesson_06_state_and_data`:

```bash
bash s10_backup/replica.sh stop      # an error is fine here: it has stopped before
bash s0_postgres/pg.sh stop
rm -rf s0_postgres/pgdata s10_backup/pgdata_replica /tmp/staydesk_time
rm -rf s7_memory_files/store
rm -f own.dump s10_backup/staydesk.dump s10_backup/night.dump s1_restart_more/notes.txt
rm -f l024_restart/.env
find l024_restart s1_restart s1_restart_more s2_state s3_tables s7_memory_files -name "*.db*" -delete
find . -path ./.venv -prune -o \( -name .pytest_cache -o -name __pycache__ \) -prune -exec rm -rf {} +
```

Git ignores all these files.

## About the stand-in model

Most scripts do not use Gemini. They use a stand-in model: a small piece of code that plays the model. It is in `robot.py`. It says only what we wrote before. So it costs nothing, and it needs no internet.

- It shows what is saved, and what the model gets to read. It does not show how well Gemini answers.
- In `long_chat.py`, the tokens are not real ones. Four letters count as one token.
- In `pay.py`, the stand-in always tries again after an error. A real model often does this, but not always.
- `bank.py` is a tiny bank on your laptop. No money moves.
- `polite.py` plays Cloud Run. `wrong_clock.py` plays two servers, and one of them has a late clock.

Only `l024_restart` talks to Gemini. Its answers are different each time.

## Good to know

- **StayDesk itself still keeps its chats and bookings in files.** In a cloud box, they are gone after an update. PostgreSQL, the payment and the outbox are small tests next to StayDesk, and not a part of it.
- Do not use this StayDesk for real guests.
- For StayDesk, today is always 5 January 2027. It sells rooms from 4 to 31 January 2027.
- `l024_restart` already has the repairs from the earlier videos. A ticket always has the last words of the chat, and the page tells the guest when the server says no (video 3). The help pages of the server are closed (video 5).
- `build.sh` and `bookings.py` in `l024_restart` are from [video 4](../lesson_04_cloud_run). This video does not use them.
- The video also talks about Cloud SQL, Memory Bank, Cloud Storage and other products. There is no code for them here. What the video says about them comes from the documentation.
- We ran everything on a Mac with PostgreSQL 17.12. The Linux commands are not tested.

## If something does not work

- **`connection refused`, port 55606.** The server does not run. Type `bash s0_postgres/pg.sh start`.
- **`initdb: command not found`, or `pg_dump` is not found.** Type the line with `export PATH` again. Each new terminal needs it.
- **`pg_dump` says `server version mismatch`.** You have two versions of PostgreSQL. The line with `export PATH` puts version 17 in the first place.
- **The server does not start.** Read the end of the file `s0_postgres/pgdata/server.log`. Perhaps another program uses the port.
- **`database "s3" does not exist`.** `clocks.py` needs `tables.py` first.
- **`connection refused`, port 55607.** The second server does not run. Type `bash replica.sh start` in the folder `s10_backup`. This always makes a new, full copy.
- **`replica.py` waits and does not end, or shows 0 for the replica too early.** The replica has lost the first server. Press Ctrl+C, and type `bash replica.sh start` again.
- **`use at least 16 characters`.** The password in `l024_restart/.env` is too short.
- **`No API key was provided`.** See "Gemini, only for `l024_restart`" above.
- **`restart.py` says `address already in use`.** Your own server still runs on port 8024. Stop it with Ctrl+C.
