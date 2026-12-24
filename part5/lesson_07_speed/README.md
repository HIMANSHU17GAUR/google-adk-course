# Part 5, video 7: Speed, make one answer fast

In this video we measure where the seconds of one answer go, shorten the work of the model, repair our own code, and look at the waiting through the eyes of a guest.

Watch the video: https://youtu.be/goiEErX49tI

StayDesk is the assistant of two small hotels. The hotels, the guests and the bookings are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`s1_timing`](s1_timing) | A stopwatch for every step of an answer, and the trace of ADK | Nothing |
| [`s2_percentiles`](s2_percentiles) | Average, p50, p95 and p99, and how many answers you must measure | Nothing |
| [`s3_parallel`](s3_parallel) | Two tools, one after another or at the same time | Nothing |
| [`s4_blocking`](s4_blocking) | One bad line stops all guests, and four repairs | Nothing |
| [`s5_database`](s5_database) | 200,000 bookings: an index, and 205 queries or one join | PostgreSQL |
| [`s6_pool`](s6_pool) | A new connection each time, or a pool | PostgreSQL |
| [`s7_cache`](s7_cache) | A cache helps, and a cache can lie | Nothing |
| [`s8_timeout`](s8_timeout) | A partner that never answers, and a limit for every wait | Nothing |
| [`s9_start`](s9_start) | What Python loads at the start, and why the first guest waits longer | Nothing |
| [`s10_budget`](s10_budget) | The speed goal as a test | Nothing |
| [`s11_together`](s11_together) | All repairs together, before and after | PostgreSQL |
| [`s12_model`](s12_model) | One model call less, less thinking, the same start, and priority | Nothing |
| [`s12_prepared`](s12_prepared) | Answers that a person wrote before | Nothing |
| [`s13_calls`](s13_calls) | A test that counts the calls of the model | Nothing |
| [`s14_waiting`](s14_waiting) | Honest words on the page when the answer is very slow | Node.js |

- "Nothing" means: no account, no key and no cost. You only need Python and the libraries.
- "PostgreSQL" and "Node.js" are free programs. You install them on your laptop. They need no account and no key.

This lesson does not need Gemini, and it does not need Google Cloud.

## Set up

### Python

You need Python 3.11 or newer. The video uses Python 3.12. Open a terminal in this folder (`lesson_07_speed`).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**You have Windows?** Use WSL. This is a Linux terminal inside Windows. Then follow the Linux commands.

### PostgreSQL, for three folders

The video uses version 17. Did you install it for lesson 6? Then you only need the line with `export`.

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

### Node.js, only for `s14_waiting`

Install it from [nodejs.org](https://nodejs.org). Then `node --version` shows a number.

### Each new terminal

Activate Python again, and type the line with `export` again. On a Mac, also type this once. Then the terminal ignores the words after `#`, and you can paste the commands below:

```bash
setopt interactive_comments
```

## The commands, in the order of the video

Each block starts in the folder `lesson_07_speed`. Your times will be different from the video. Compare only the sizes. Some scripts need almost a minute, because they really wait.

### 1. Measure first

**The starting point.** The first run in the video is the real Gemini. The script is in [lesson 3](../lesson_03_people_and_page): `l012_chat/first_word.py`. It needs a key.

**Where do the seconds go?**

```bash
cd s1_timing
python one_answer.py         # one answer, step by step
python adk_spans.py          # the same answer, as a trace of ADK
cd ..
```

The stopwatch is in `timing.py`.

**The average guest does not exist.**

```bash
cd s2_percentiles
python many_answers.py       # 200 answers
python how_many.py           # how many answers are enough?
python two_hotels.py         # percentiles cannot be averaged
cd ..
```

### 2. The work of the model

**One call less, or two tools in one turn.**

```bash
cd s12_model
python no_last_call.py       # does StayDesk need the last call?
cd ..

cd s3_parallel
python two_tools.py          # the video shows the first two lines here
cd ..
```

**Less thinking.**

```bash
cd s12_model
python think_less.py         # does the thinking level arrive?
cd ..
```

**Write less, read less.**

```bash
cd s1_timing
python stream_or_not.py      # live words, or all at once
cd ..

cd s12_model
python what_it_reads.py      # rules, tools and chat, in characters
python same_start.py         # how much of the start is the same?
python priority.py           # two ways to ask for priority
cd ..
```

- The form of the reader, with `found`, `answer` and `source`, is in `s12_model/staydesk/answering.py`.
- Two tables in the video are older runs with the real Gemini: `compare_cost.py` is in [part 3, `l12_efficiency`](../../part3/l12_efficiency), and `compare_models.py` is in [part 3, `l17_compare`](../../part3/l17_compare). Both need Gemini.

### 3. Our own code

**One waiter for all guests.**

```bash
cd s4_blocking
python ten_guests.py         # one slow partner, nine other guests
python all_need_it.py        # all ten need the partner
python find_it.py            # Python tells you who blocks
cd ..

cd s3_parallel
python two_tools.py          # now look at all six lines
cd ..
```

Do you want to find a blocking tool in your own agent? Start your program with `PYTHONASYNCIODEBUG=1` in front, for example `PYTHONASYNCIODEBUG=1 python my_agent.py`.

**The database.** First start our own small server, and fill it:

```bash
bash pg.sh start
cd s5_database
python db.py                 # makes 200,000 bookings
cd ..
```

You see `accepting connections`, and then `200,000 bookings are ready`. The first time, `pg.sh` makes a new server in the folder `pgdata`. It needs about 300 MB. Only your laptop can reach it, on port 55107. Its password is in the code, and it is only a toy. Never do this on a real server.

After a restart of your laptop, type `bash pg.sh start` again.

```bash
cd s5_database
python index.py              # one guest in 200,000 bookings
python index_or_not.py       # there is an index. Is it used?
python index_price.py        # what does an index cost?
python n_plus_one.py         # 205 queries, or one join
cd ..

cd s6_pool
python pool.py               # a new connection, or an open one
python pool_size.py          # not in the video: how many connections?
cd ..
```

In `index_price.py`, the line with one index shows 13.4 MB in some runs, and 14.8 MB in others. Both are fine.

In the last line of `index_or_not.py`, the index does not help. The video names the repair: an index on `lower(email)`. Try it:

```bash
psql postgresql://staydesk:laptop-only@127.0.0.1:55107/postgres \
  -c "CREATE INDEX by_small_email ON guests (lower(email))"
cd s5_database
python index_or_not.py       # no Seq Scan in the last line any more
cd ..
```

**A cache helps, and a cache can lie.**

```bash
cd s7_cache
python same_questions.py     # the key decides
python old_rooms.py          # the cache lies to Asha
cd ..
```

**Limits, and the first guest.**

```bash
cd s8_timeout
python normal_limits.py      # how long do our libraries wait?
python hanging.py            # the partner hangs
python workflow_limit.py     # a limit in a workflow
cd ..

cd s9_start
python imports.py            # which library is slow to load?
python no_bytecode.py        # without the translated copies (.pyc)
python first_answer.py       # the first guest pays for the others
python first_answer.py early # we load everything at the start
cd ..
```

In `imports.py`, your list can have other names than the video. There are more libraries on our laptop than in `requirements.txt`.

### 4. What the guest feels

The folder `s11_together` needs the server and the bookings from part 3 above.

**Honest words while she waits.**

```bash
cd s11_together
python guest_sees.py before  # what Asha reads, and when
cd ..

cd s14_waiting
node try_waiting.mjs         # a normal answer, and a very slow one
cd ..
```

**Answers that are already there.**

```bash
cd s12_prepared
python first_words.py        # with and without prepared answers
python who_wrote_it.py       # two places in ADK
python -m pytest -q          # green: the answers are still true
DOCUMENTS=new_documents python -m pytest -q --tb=short    # red
cd ..
```

The last test must be red. In `new_documents`, check-in at Seaview is at 15:00, and the prepared answer still says 14:00.

The video types `pytest`. Here we type `python -m pytest`. It does the same.

**All repairs, before and after.**

```bash
cd s11_together
python steps.py              # five versions of one desk
python guest_sees.py after   # the same question, after all repairs
python many.py               # thirty guests at the same moment
python one.py before         # not in the video: every step
python one.py after
cd ..
```

In `steps.py`, the better database code saves only some hundredths of a second for one guest. On a busy laptop, the number under `saved` can even be below zero. Then run the script again.

**A test that keeps it fast.**

```bash
cd s10_budget
python -m pytest -q -s --tb=short                 # green
ASK_CLUB=yes python -m pytest -q -s --tb=short    # one test is red
cd ..

cd s13_calls
python -m pytest -q                               # green
FRIENDLY=yes python -m pytest -q --tb=short       # one test is red
cd ..
```

The red tests are right. They stop the slow idea of a colleague.

## Use it in the real StayDesk

The real StayDesk with its page is in [lesson 3](../lesson_03_people_and_page), in the folder `l012_chat`. Work in a copy of this folder.

**The two sentences for a slow day.**

1. Copy `s14_waiting/waiting.js` into the folder.
2. In `guest.html`, write this line above the line with `guest.js`:

   ```html
   <script src="/waiting.js"></script>
   ```

3. In `app.py`, in the function `small_files`, add the name of the new file:

   ```python
   if f"{name}.{kind}" in ("style.css", "guest.js", "waiting.js"):
   ```

4. In `guest.js`, add four lines to the function `send`:

   ```js
   const status = bubble("busy", "StayDesk is reading ...");
   const wait = patience((t) => { status.textContent = t; });  // new
   wait.news();                                                // new
   let live = null;
   await stream("/say", { text, answer_to }, (m) => {
     wait.news();                                              // new
     // ... the other lines stay as they are
   }).catch(() => bubble("staydesk", LOST));
   wait.stop();                                                // new
   status.remove();
   ```

You can see both sentences without Gemini. In `stand_in_app.py`, change the first `sleep(1)` to `sleep(12)`. Start this server as lesson 3 shows, and write "Hello". The sentences come after 5 and after 10 seconds.

**The prepared answers.**

1. Copy `s12_prepared/prepared.py` into the folder.
2. In `staydesk/agent.py`, import it, and change the callback of `root_agent`:

   ```python
   from prepared import prepared
   ```

   ```python
   before_agent_callback=[before_the_model, prepared],
   ```

`before_the_model` stays first. It is for emergencies.

You can try this without Gemini, too. Start `stand_in_app.py` as before, and write "When is breakfast?" The answer is there at once.

## The tests

There are 35 small tests. They need no key. Without PostgreSQL, six of them are skipped. Many folders have files with the same name, so each folder is tested alone:

```bash
for folder in s1_timing s2_percentiles s3_parallel s4_blocking s5_database \
              s6_pool s7_cache s8_timeout s10_budget s11_together \
              s12_prepared s13_calls; do
  (cd $folder && python -m pytest -q)
done
```

The video says: if one tool raises an error, ADK stops the others. The proof is the last test in `s3_parallel/test_parallel.py`.

## Try it yourself

1. **Find the longest step in your own agent.** Your agent is in a folder, for example `my_agent`, with the file `agent.py` inside. Copy `s1_timing/timing.py` next to this folder, and not into it. Beside it, write a new file `my_time.py`:

   ```python
   import asyncio

   from google.adk.agents.run_config import RunConfig, StreamingMode
   from google.adk.apps import App
   from google.adk.runners import InMemoryRunner
   from my_agent.agent import root_agent  # your folder
   from timing import Timing

   QUESTION = "Can I bring my dog?"  # your question
   LIVE = RunConfig(streaming_mode=StreamingMode.SSE)


   async def main():
       timing = Timing()
       app = App(name="my_test", root_agent=root_agent, plugins=[timing])
       runner = InMemoryRunner(app=app)
       for chat in ("warm up", "test"):  # only the second one counts
           await runner.run_debug(
               QUESTION, session_id=chat, run_config=LIVE, quiet=True
           )
       timing.show()


   asyncio.run(main())
   ```

   Then run `python my_time.py`. An agent with Gemini needs your key, and it can cost a little. The [main README](../../README.md#run-a-plain-python-script) shows how to load it.

2. **Write three prepared answers, and the test for them.** Change the list `PREPARED` in `s12_prepared/prepared.py`. The first text is the name of a section in the folder `documents`, for example `Parking`. Then run `python -m pytest -q` in the folder `s12_prepared`.
3. **Every 30th guest.** In `s10_budget/desk.py`, change `% 10` to `% 30`. Run the test with `ASK_CLUB=yes` again. Is it still red? Why? Then take your change back.
4. **Use your chat on a phone, outside.** Count the silent seconds.

## Clean up

Nothing runs in the cloud, and nothing costs money.

Stop the server on your laptop, and delete what the scripts made. Run this in the folder `lesson_07_speed`:

```bash
bash pg.sh stop
rm -rf pgdata
find s7_cache s12_model -name "*.db*" -delete
find . -path ./.venv -prune -o \( -name .pytest_cache -o -name __pycache__ \) -prune -exec rm -rf {} +
```

Git ignores all these files.

## About the stand-in model

No script here uses Gemini. A small piece of code plays the model. It is in `robot.py`. It waits for some seconds, and then it says what we wrote before. So it costs nothing, and it needs no internet. Four scripts in `s12_model` have their own small robot. It only shows what the model would get.

- It shows how ADK and our own code use the time. It does not show how fast or how good Gemini is.
- Its waiting times come from one real run with Gemini. But two of them are our guess: 0.4 seconds for the search, and 4.5 seconds for the reader. Only their sum is calculated from the real run.
- From the version "+ both tools at once" on, the robot always asks for both tools in one turn, because we wrote it so. Gemini decides this by itself.
- The mix in `many_answers.py`, the questions in `same_questions.py` and the long answer in `stream_or_not.py` are invented.
- In `s10_budget` and `s13_calls`, the robot does not wait at all. So the tests measure only our own part.

## Good to know

- **The version "+ no second agent" is fast, but nobody has checked its answers.** The reader and the check of the source are gone. Test it with real chats before you use it.
- The priority header arrives in the request. We did not try it with the real Gemini.
- The network in `slow_road.py` is only a pretend network. It holds everything for one millisecond in each direction. It is not a measured cloud network.
- `s12_model/staydesk` is a copy of StayDesk from lesson 3. Two scripts read its rules and its tools. Do you want to talk to StayDesk? Use lesson 3.
- `timing.py` keeps one answer at a time. The agent that you give to the app must be the one that talks to the guest. If a tool raises an error, `show()` does not work.
- `cache.py` has no maximum size. For real guests, take a ready library with a size limit.
- `@limit` works only above an `async def` tool that really uses `await`.
- We ran everything on a Mac with PostgreSQL 17.12. The Linux commands are not tested.

## If something does not work

- **`Connection refused`, port 55107, or `PoolTimeout: pool initialization incomplete`.** The server does not run. Type `bash pg.sh start`.
- **`initdb: command not found`.** Type the line with `export PATH` again. Each new terminal needs it.
- **`ensurepip is not available`, on Linux.** Type `sudo apt install python3-venv`, and make the folder `.venv` again.
- **`relation "bookings" does not exist`, or `"guests"`.** The server is empty. Type `python db.py` in the folder `s5_database`.
- **The server does not start.** Read the end of the file `pgdata/server.log`. Perhaps another program uses the port.
- **`address already in use`, port 55108.** Another script with the pretend network still runs. Press Ctrl+C, and run only one of them at a time.
- **A test says `skipped`.** It needs the server. Type `bash pg.sh start`, and then `python db.py`.
- **`p95 is ... s, allowed: 0.3 s`, without `ASK_CLUB`.** Your laptop is very busy. Close some programs, and run the test again.
