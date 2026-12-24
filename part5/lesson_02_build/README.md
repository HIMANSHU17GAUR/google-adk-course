# Lesson 2: Build StayDesk the right way

In this video we plan StayDesk, an assistant for a small hotel, then build its database, its booking tools and its booking workflow, step by step.

Watch the video: https://youtu.be/FDaeZ9Eap4M

The hotels, the guests and the bookings are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| `l006_design` | Counts one day at the front desk. Checks a design page for holes. | Nothing |
| `count` | Counts the model calls of three designs: one agent, a manager who hands over, a manager who asks a helper. | Nothing |
| `l007_data` | Five tables that refuse wrong bookings. Small tests with SQL. | Nothing. Some tests use the `sqlite3` program. |
| `l008_tools` | Booking tools for many guests at the same time. The race, the transaction, the key for every wish, and the tests. | Nothing |
| `l009_team` | One agent that talks, and one workflow that books. | Gemini for `chat.py` and `count.py`. Nothing for the other files. |

This lesson does not need a Google Cloud project.

## Set up

You need Python 3.11 or newer. The video uses Python 3.12.

Open a terminal in this folder (`lesson_02_build`). All commands below start here.

If you already have a virtual environment for this course, activate it, and go to the last command. If not, make one.

Mac or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Then install the libraries:

```bash
pip install -r requirements.txt
```

On a Mac, the terminal does not know comments (the text after `#`) at first. Type this once in each new terminal, and then you can copy full lines:

```bash
setopt interactive_comments
```

## 1. From a wish to a design

```bash
cd l006_design
python make_log.py                         # makes one day: 168 requests
python sort_needs.py                       # who does what?
python check_design.py first_draft.yaml    # 9 holes
python check_design.py design.yaml         # 0 holes
cd ..

cd count
python count_calls.py                      # 2, 3 and 4 model calls
cd ..
```

In `sort_needs.py` you can change `0.10` to `0.15`. Run it again and look at the questions.

## 2. The data

Why is money a whole number? Start `python`, and type these lines one by one:

```python
0.1 + 0.2
0.1 + 0.2 == 0.3
2 * 650_000
2 * 650_000 // 100
```

Close Python with `exit()`. Then run the scripts:

```bash
cd l007_data
python refuses.py                              # five wrong rows, five refusals
python two_ways.py                             # makes a new demo.db with two bookings
sqlite3 -echo demo.db < foreign_keys.sql       # the forgotten line
python soft_types.py                           # two wrong rows that still get in
python every_night.py                          # one check for every night
python arrivals.py 2027-01-08                  # who arrives on this day?
sqlite3 -echo demo.db < index.sql              # before and after an index
python inject.py                               # two ways to put a value into SQL
sqlite3 -echo demo.db < new_column.sql         # a new column in a full table
cd ..
```

- `foreign_keys.sql` and `new_column.sql` each show one error. That is the point of the test.
- To run the SQL files again, run `python two_ways.py` first. It makes a new `demo.db`.
- A Mac already has the program `sqlite3`. On Linux or Windows you may have to install it from [sqlite.org](https://www.sqlite.org/download.html).
- On Windows, use the normal command window (`cmd`) for the lines with `<`. PowerShell does not know this sign.
- `arrivals.sql` is the question with the word `JOIN` that you see in the video.
- To see the answer about Kabir, add `("Kabir", "2027-01-09", "2027-01-10")` to the list `BOOKED` in `two_ways.py`.

## 3. The tools

```bash
cd l008_tools
python show_tool.py                  # the card that ADK makes from a function
python returns.py                    # what the model reads after a tool
python on_error.py                   # a calm answer when a tool breaks
python race.py careless 20           # 20 guests, 1 room: sometimes sold twice
python isolation.py                  # who sees a change, and when?
python race.py tools 20              # the same race with the safe tools
python twice.py                      # two taps, one booking
python trap.py                       # book, cancel, book: the trap
python cancel.py                     # a better way to cancel
python confirm.py                    # ADK asks for a yes
python -m pytest -q                  # 5 tests
cd ..
```

- `race.py` starts 20 small programs at the same time. With the careless code, the numbers change in every run.
- `tools.py` is the same code as `staydesk/tools.py` in `l009_team`. Only one import line is different.
- Three pieces of code have no file name in the video. "A plan for the unexpected" is in `on_error.py`, "Cancel, with the same ideas" is in `cancel.py`, and "Let ADK ask for a yes" is in `confirm.py`.

Can you trust green tests? Break `tools.py` on purpose, as in the video. Run the tests after each change, and then put the code back:

| What you break | What turns red |
|---|---|
| Delete ` AND free > 0` in `write_booking` | 2 of 5 tests |
| In `book_room`, change `"COMMIT" if answer["booked"] else "ROLLBACK"` to `"COMMIT"` | 1 of 5 tests |
| In `write_booking`, delete `if old:` and the two lines of its `return` | 1 of 5 tests |

## 4. The team and the workflow

These commands need no model:

```bash
cd l009_team
python typo.py                       # one wrong letter in a route
python pause.py ask                  # asks the question, then the program ends
python pause.py yes                  # a new program brings the yes
python -m pytest -q test_booking.py  # 8 tests for the workflow
python -m pytest -q test_team.py     # the agent and the workflow together
```

The scripts `chat.py` and `count.py` talk to Gemini. They need your settings from the file `.env`, in the main folder of the repository. If you have no `.env` yet, the page of lesson 1 shows [how to make one](../lesson_01_start/README.md#settings-for-gemini).

Stay in `l009_team`, and load the file into your terminal. Do this again in each new terminal.

Mac or Linux:

```bash
set -a; source ../../../.env; set +a
```

Windows (PowerShell):

```powershell
Get-Content ..\..\..\.env | Where-Object { $_ -match '^\s*[^#].*=' } | ForEach-Object { $k, $v = $_ -split '=', 2; Set-Item "Env:$($k.Trim())" $v.Trim() }
```

Then run the scripts:

```bash
python chat.py                       # one guest, from the question to the booking
python count.py 1                    # 9 short chats with Gemini
python count.py 5                    # the count in the video: 45 short chats
cd ..
```

Gemini gives new words in every run. So your text, and also your numbers in `count.py`, can be different from the video.

## Try it yourself

1. In `l009_team/chat.py`, change the last line of the guest from `Yes` to `Maybe`. What does StayDesk say? Is there a booking? This task needs Gemini.
2. Copy the first test in `test_team.py`. Answer `Maybe`, and check that the model speaks last. Then put a wrong letter into the route `stop` of `decide`, in `staydesk/booking.py`. Your test must turn red. One answer is in `test_maybe.py`. Try it alone first.
3. Build a workflow `cancelling` with the same four steps: look up the booking, ask, decide, cancel. How do you know that this booking belongs to this guest? `l008_tools/cancel.py` can help you with the last step. There is no answer file for this task.

## Clean up

Nothing runs in the cloud, so there is nothing to switch off. Only `chat.py` and `count.py` use Gemini. If your key is a paid key, each run costs a little.

The scripts make small files, such as `demo.db`, `try.db`, `chat.db` and `open.json`. You can delete them at any time.

## About the stand-in model

Some scripts use a stand-in model. It is a small piece of code that plays the model. It says only the lines that we wrote before. It needs no key and no internet, and it costs nothing.

- You find it in `count_calls.py`, `returns.py` and `stand_in.py`. The files `on_error.py`, `confirm.py`, `typo.py`, `pause.py`, `test_team.py` and `test_maybe.py` use `stand_in.py`.
- It tests our code. It does not show how Gemini behaves. For that, run `chat.py` and `count.py`.
- `count_calls.py` counts how many calls each design needs at least. With Gemini, it can be more.

## Good to know

- `cancel.py` is a sketch. It has no `ROLLBACK` after an error. Add one before you use it in a real project.
- In `schema.sql`, the text ids have no `NOT NULL`. SQLite then accepts a row without an id. In your own tables, write `TEXT NOT NULL PRIMARY KEY`.
- `show_tool.py` uses a private function of ADK 2.17.1. It can change in a later version.
