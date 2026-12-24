# Part 5, video 9: What does one chat cost?

In this video we find out where the money goes, measure every chat, spend less without worse answers, and set limits that stop an accident.

Watch the video: https://youtu.be/cSLBN1vKkQE

StayDesk is the assistant of two small hotels. The hotels, the guests and the bookings are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`s1_prices`](s1_prices) | All prices in one file, and the price of one chat | Nothing |
| [`s2_meter`](s2_meter) | A plugin that writes down every call of the model, and three ways to count wrong | Nothing |
| [`s3_long_chat`](s3_long_chat) | Why a long chat gets expensive | Nothing |
| [`s4_bookings`](s4_bookings) | What one booking costs | Nothing |
| [`s5_loop`](s5_loop) | A loop that never ends, and the limit that stops it | Nothing |
| [`s6_daily_limit`](s6_daily_limit) | A limit for each guest and day | Nothing |
| [`s7_routing`](s7_routing) | Easy questions go to a cheaper model | Nothing |
| [`s8_less_output`](s8_less_output) | Shorter answers, less thinking, and a hard limit for the output | Nothing |
| [`s9_month`](s9_month) | The bill of one month for three hotel groups | Nothing |
| [`s10_report`](s10_report) | The five most expensive chats of a day, and why | Nothing |
| [`s12_meter`](s12_meter) | One real answer, a helper agent, a broken table, and shared costs | Nothing. `bill_by_hotel.sql` needs Google Cloud with a small cost |
| [`s13_cheaper`](s13_cheaper) | Cheaper summaries, fewer calls, short tool results, and safe tools for a small model | Nothing |
| [`s14_limits`](s14_limits) | A limit for a whole hotel, the worst month, a strange day, and build or buy | Nothing |

- "Nothing" means: no account, no key and no cost. You only need Python and the libraries.
- "Google Cloud" means: you need a project and a bill. This is only one file. We did not run it, and you can leave it out.
- There is no folder `s11`. Nothing is missing.
- Some files are in many folders, for example `prices.py` and `prices.toml`. They are copies. So each folder works alone.

The commands of this lesson do not need Gemini. Only the first exercise at the end, with your own agent, needs your key.

## The prices: please read this first

- All prices are **list prices of 24 December 2026**, in US dollars, without tax and without a discount.
- **All money here is calculated.** We never compared it with a real bill.
- Prices change. **Open the price pages yourself** before you decide anything.

| Price | Page |
|---|---|
| The models | https://cloud.google.com/model-garden/pricing |
| Cloud Run | https://cloud.google.com/run/pricing |
| Cloud SQL | https://cloud.google.com/sql/pricing |
| Logs | https://cloud.google.com/products/observability/pricing |
| CX Agent Studio, only in `build_or_buy.py` | https://cloud.google.com/products/gemini-enterprise-for-customer-experience/cx-agent-studio/pricing |

One price has an end date. Gemini 3.8 Flash costs half until 31 December 2026. From 1 January 2027, it costs the full price. Our tables use the full price.

**You found a new price?** Change it in `s1_prices/prices.toml`, and change the date there, too. Then copy the file into all folders:

```bash
for folder in s[2-9]* s1[0-4]*; do
  cp s1_prices/prices.toml $folder/
done
```

- Some numbers are not in this file. Look at `CHAT` in `month.py` (this file is in two folders), at the first lines of `share.py`, at `0.4371` in line 84 of `new_names.py`, and at `SESSION` in `build_or_buy.py`.
- After a change, some tests are red, because they check our old numbers. This is right.

## Set up

You need **Python 3.12 or newer**. The video uses Python 3.12. With Python 3.11, the plugins of this lesson do not start.

Open a terminal in this folder (`lesson_09_cost`). You do not need your `.env` file here.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

In each new terminal, activate Python again with the second line.

**You have a Mac?** Type this once in each terminal. The first terminal needs it, too. Then the terminal ignores the words after `#`, and you can paste the commands below:

```bash
setopt interactive_comments
```

**You have Windows?** Use WSL. This is a Linux terminal inside Windows. Then follow the same commands.

## The commands, in the order of the video

Each block starts in the folder `lesson_09_cost`. You should see the same numbers as in the video. Most scripts need only a few seconds.

### 1. Where the money goes

**The price of one chat.** All prices are in `prices.toml`. The small function that calculates is in `prices.py`.

```bash
cd s1_prices
python one_chat.py           # the average of eight real chats
python show.py               # our price list. Not in the video
cd ..
```

**A chat gets longer.** The bars in the video are the column `send all`.

```bash
cd s3_long_chat
python growth.py             # 1, 5, 10, 20 and 50 questions in one chat
cd ..
```

**One month, and one booking.**

```bash
cd s9_month
python month.py              # one question in each chat
python month.py 9.6          # ten questions in each chat
cd ..

cd s4_bookings
python unit_cost.py          # what does one booking cost?
cd ..
```

### 2. Measure each chat

**The small bill inside one real answer.**

```bash
cd s12_meter
python look.py
cd ..
```

**A plugin writes every call down.** The plugin is in `meter.py`. The app that uses it is in `desk.py`.

```bash
cd s2_meter
python one_evening.py guest      # who costs the most?
python one_evening.py hotel
python one_evening.py feature    # the bars in the video
cd ..

cd s12_meter
python share.py                  # who pays for the database?
cd ..
```

**Four ways to count wrong.**

```bash
cd s2_meter
python streaming.py          # trap 1: live answers count twice
python helper.py             # trap 2: a helper agent stays with the right chat
cd ..

cd s12_meter
python two_books.py          # trap 2 again: the saved chat does not know the helper
cd ..

cd s2_meter
python hidden.py             # trap 3: the call that our meter never sees
cd ..

cd s12_meter
python broken.py             # trap 4: the table is away
cd ..
```

The output of `helper.py` is not in the video. The repair for trap 4 is the class `CarefulMeter` in `broken.py`.

**Labels, and the five most expensive chats.**

```bash
cd s2_meter
python labels.py             # what the model gets with each call
cd ..

cd s10_report
python report.py             # the five most expensive chats, and why
cd ..
```

The question for the bill of Google is in `s12_meter/bill_by_hotel.sql`. See "The bill of Google" below.

### 3. Spend less without getting worse

**Which change saves the most?**

```bash
cd s8_less_output
python what_helps.py
cd ..
```

**Long chats.**

```bash
cd s3_long_chat
python growth.py             # summary, cache, or both?
cd ..

cd s13_cheaper
python summary_writer.py     # five ways to handle old questions
cd ..
```

**Less work for one answer.**

```bash
cd s13_cheaper
python fewer_calls.py        # four calls, or two?
python short_result.py       # the whole table, or ten rows?
cd ..

cd s8_less_output
python cut.py                # a hard limit for the output
python settings.py           # both settings in ADK. Not in the video
cd ..
```

**A small model for easy questions.** The rule is in `router.py`.

```bash
cd s7_routing
python compare.py            # five candidates, now with prices
python which_model.py        # who gets which question?
python savings.py            # the bars in the video
cd ..

cd s13_cheaper
python strict_router.py      # a fooled model that cannot book
cd ..
```

**The gate and the whole bill.**

```bash
cd s13_cheaper
python cents_door.py         # tokens say ok, cents say stop
cd ..

cd s9_month
python month.py 0.31         # one month with our router
cd ..
```

The table "A cache by hand" is calculated in the last test of `s13_cheaper/test_cheaper.py`.

### 4. Limits and habits

**One question, 32 dollars.** No money is spent here. A stand-in plays the model.

```bash
cd s5_loop
python loop.py               # half a minute
python friendly.py           # what does the guest read?
python helper.py             # a limit of 15, and 225 calls
cd ..
```

**A limit for each guest and day.** The plugin is in `limit.py`.

```bash
cd s6_daily_limit
python one_day.py            # two days, three guests
python together.py           # 40 messages in the same moment
cd ..

cd s14_limits
python new_names.py          # a robot with 1,000 names. Ten seconds
cd ..
```

The second limit, for the whole hotel, is in `hotel_limit.py`.

**The worst month, a strange day, and build or buy.**

```bash
cd s14_limits
python worst_month.py
python odd_day.py
python build_or_buy.py
cd ..
```

## The tests

There are 62 small tests. They need no key. They take less than one minute. Many folders have files with the same name, so each folder is tested alone:

```bash
for folder in s1_prices s2_meter s3_long_chat s4_bookings s5_loop \
              s6_daily_limit s7_routing s8_less_output s9_month \
              s10_report s12_meter s13_cheaper s14_limits; do
  (cd $folder && python -m pytest -q)
done
```

You see some warnings with the words `The plugins argument is deprecated`. They are fine. They come from inside ADK.

## Try it yourself

1. **Put the meter into your own agent.** Copy `meter.py`, `prices.py` and `prices.toml` from `s2_meter`. Put them next to the folder of your agent, and not inside it:

   ```text
   meter.py
   prices.py
   prices.toml
   my_agent/
     __init__.py
     agent.py
   ```

   Then write this at the end of `agent.py`. The name of the app is the name of the folder:

   ```python
   from google.adk.apps import App
   from meter import Meter

   app = App(
       name="my_agent",
       root_agent=root_agent,
       plugins=[Meter("usage.db")],
   )
   ```

   Start `adk web` in the folder with `meter.py`, and ask five questions. This needs your key, and it can cost a little. Which part costs the most? Look into the table with this small script. Save it as `parts.py`, next to `meter.py`:

   ```python
   import sqlite3

   from prices import PRICES, cents

   SUMS = """SELECT model, sum(input), sum(cached), sum(thinking),
   sum(answer) FROM usage GROUP BY model"""
   db = sqlite3.connect("usage.db")
   for model, read, cached, thought, said in db.execute(SUMS):
       print(model)
       if model not in PRICES:
           print("no price in prices.toml")
           continue
       print(f"input    {cents(model, read, 0, cached):.3f} cents")
       print(f"thinking {cents(model, 0, thought):.3f} cents")
       print(f"answer   {cents(model, 0, said):.3f} cents")
   ```

   - You see `no price in prices.toml`? Then another model has answered. Add this model with its price, the date and the page.
   - The column `hotel` is empty, because your agent does not know a hotel. This is fine.
   - The new file `usage.db` holds the IDs of your guests. Do not put it on GitHub.

2. **A limit of 10.** Open `s5_loop/loop.py`. In line 45, write 10 in both places. What does the question cost now?

   <details>
   <summary>The answer</summary>

   0.03 dollars. That is about 3.3 cents.

   </details>

3. **More money for the hotel.** Open `s14_limits/hotel_limit.py`. In line 11, change `limit=100.0`. Then run `python new_names.py`. How much is enough, so that Asha gets an answer? Look at the second line of the table, `guest, then hotel`. The words `hotel 100 cents` above the table are fixed text and do not change.

   <details>
   <summary>The answer</summary>

   440 cents are enough. 438 are not. The 1,000 answers for the robot cost 437.1 cents. And for each new call, one more cent must be free.

   </details>

   After your change, two tests of `s14_limits` are red, because they check a limit of 100 cents. Write `100.0` back when you are done.

4. **Your own worst month.** You change two files in `s14_limits`:

   - `month.py`, line 21: your hotels, the chats of one day in each hotel, the waiting copies, and your database. The lines above it say which number is which. Keep the name `"2 hotels"`, because `worst_month.py` looks for it.
   - `worst_month.py`, lines 8 to 11: your hotels, your limit for one day, your copies, and the part of the chats with a booking.

   Then run `python worst_month.py`. Some words are fixed text, for example "Two hotels" and "one machine". Your limit for one day is printed without cents: 2.50 becomes "2 dollar". The calculation is still right. And after your change, one test is red, because it checks our numbers.

5. **Three numbers for a manager.** Write them on one page: a normal month, the worst month, and a month with ten times more guests. `worst_month.py` prints all three.

## The bill of Google

You can leave this part out. We did not run it. It needs Google Cloud, and it can cost a little.

`s12_meter/bill_by_hotel.sql` asks the real bill: what does each hotel cost?

1. The bill must arrive in BigQuery. This is called a billing export. Only a person with rights for the billing account can switch it on. The page of Google shows how: [Set up the export](https://docs.cloud.google.com/billing/docs/how-to/export-data-bigquery-setup).
2. Your calls need the label `hotel`. `s2_meter/labels.py` shows how to write it. With a key from Google AI Studio, ADK takes the labels away.
3. Open the file, and write in the name of your own table. Then paste the question into BigQuery.

The name of your table ends with the ID of your billing account. So do not put your changed file on GitHub.

## Clean up

On your laptop, nothing costs money. The tables of the scripts live only in memory. Python makes some small folders. Delete them like this, in the folder `lesson_09_cost`:

```bash
find . -path ./.venv -prune -o \( -name .pytest_cache -o -name __pycache__ \) -prune -exec rm -rf {} +
```

Git ignores these folders.

Did you switch on a billing export only for this lesson? Then switch it off again, and delete its tables in BigQuery.

## About the stand-in model

No script here talks to Gemini. Where an agent runs, a stand-in plays the model. It is a small piece of code. It does not think, and it does not count tokens. So it costs nothing, and it needs no internet.

- `s2_meter/robot.py` gives back token counts that we wrote down before. They are in `calls.toml`.
- In `streaming.py`, the stand-in sends the pieces. The part of ADK that joins them is the real one.
- In `hidden.py`, the size of the summary is only an example.
- `s5_loop/robot.py` always asks for the next page. Its tokens come from a formula. The formula fits two real runs of Part 4, with 10 and with 41 calls. All after that is calculated.
- In `s6_daily_limit` and `s14_limits`, every answer costs 0.44 cents.
- `which_model.py` only shows which model gets the question. It does not show if the answer is good.
- In `strict_router.py`, the stand-in always tries to book a room.

The other scripts have no model at all. They only calculate.

## What is real, and what is made up

- **Real:** the token counts in `calls.toml`. They come from eight chats of the shop assistant of Part 3, with Gemini 3.5 Flash. Each chat has only one message.
- **Real:** the results in `measured.toml`. We measured them in Part 3 with 15 test questions. A difference of one or two questions can be luck.
- **Real:** the answer in `one_answer.json`. It is about a TV, because the shop assistant wrote it.
- **Made up:** the hotel questions next to the token counts, the days, the bookings and the hotel groups.
- **Calculated:** all money. In `growth.py`, the column `cache` is the best case. Google does not promise it. In `fewer_calls.py`, the second line was never recorded.

## Good to know

- **Before real guests come**, take `CarefulMeter` from `s12_meter/broken.py`. With the simple meter, a broken table also stops the answer for the guest. Copy the class to the end of your `meter.py`, and also copy the lines `import logging` and `log = ...`. Then write `CarefulMeter` in place of `Meter` in your agent.
- The meter does not see the calls that write summaries. Take their tokens from the saved chat.
- Our rule in `router.py` is very simple. "Is breakfast okay for my allergy?" goes to the small model, and this is wrong. The video says how to repair it: write `allergy` into `HARD`, in line 12. We left the file as you see it in the video. There is a copy in `s13_cheaper`.
- `limit.py` takes the day from the clock of the server. In the cloud, this is often world time, and not the time of your hotel.
- Two plugins of one app need two different names.
- In real life, the tables belong in PostgreSQL, so that all copies of your server share them. We tried the question `TAKE` from `limit.py` there, too. For the money, take `DOUBLE PRECISION` or `NUMERIC` in PostgreSQL, and not `REAL`.
- The month in `s9_month` does not have everything. Search, network, backups, tax and people are missing.
- These scripts are small tests next to StayDesk. They are not a part of it.
- We ran everything on a Mac, except `bill_by_hotel.sql`. Linux and Windows are not tested.

## If something does not work

- **`No matching distribution found for google-adk==2.17.1`.** Your Python is much too old. This is often the case with the Python that comes with a Mac. Look with `python3 --version`, and install 3.12 or newer from https://www.python.org/downloads/.
- **`'autocommit' is an invalid keyword argument for Connection()`.** Your Python is too old. You need 3.12 or newer. Look with `python --version`. Then delete the folder `.venv`, and make it again with the newer Python.
- **`could not convert string to float: '#'`, or `no matches found`.** You have a Mac, and it reads the words after `#`. Type `setopt interactive_comments`, and try again.
- **`No module named 'google'`.** Python is not activated. Type `source .venv/bin/activate` in the folder `lesson_09_cost`.
- **`No module named 'prices'` or `No module named 'meter'` in your own agent.** The three files must be next to the folder of your agent. And you must start `adk web` there.
- **The test `test_every_folder_has_the_same_prices` is red.** You changed the prices in one folder only. See "The prices" above.
- **`loop.py` prints two lines, and then nothing.** Wait. It plays 1,000 calls. On a slow laptop, this can take one minute.
