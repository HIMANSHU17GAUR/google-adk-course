# Part 5, video 3: Documents, people, a page, a gate

In this video StayDesk learns to answer from the hotel documents, to call a person, and to talk on a web page, and then we build a gate that tests every change.

Watch the video: https://youtu.be/1tznbDb7kiQ

StayDesk is the assistant of two small hotels, Seaview and Garden. The hotels, the guests and the bookings are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`l010_documents`](l010_documents) | Finds the right section, answers with its source, and says when it does not know | **Gemini** for `invent.py`, `measure.py` and `honest.py`. **Gemini once** for `similarity.py` and `fresh.py`: they read a file that `measure.py` makes. **Nothing** for the others |
| [`l011_handover`](l011_handover) | Calls a person, writes a ticket, and stays quiet until the person is finished | **Gemini** for `both_sides.py`, `count.py` and `roses.py`. **Nothing** for the others |
| [`l012_chat`](l012_chat) | A small web server, a page for guests and a page for the front desk | **Gemini** for `app.py` and `first_word.py`. **Nothing** for the tests, `eight_events.py` and `stand_in_app.py` |
| [`l013_gate`](l013_gate) | One command that checks the code, real chats, time and cost | **Gemini** for `gate.py`. **Nothing** for the tests and `test_the_check.py` |

"Nothing" means: no account, no real key and no cost. You only need Python and the libraries.

This lesson does not need Google Cloud. You can run everything on your laptop.

## Set up

You need Python 3.11 or newer. The video uses Python 3.12. Open a terminal in this folder (`lesson_03_people_and_page`).

Mac or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### A key, or no key?

StayDesk makes its Gemini client when it starts. So each script that uses StayDesk wants to see a key, also when it never calls Gemini.

**You only want the parts that need nothing?** Then any text is enough:

```bash
export GOOGLE_API_KEY=any-text          # Mac or Linux
```

```powershell
$env:GOOGLE_API_KEY = "any-text"        # Windows
```

**You want to talk to Gemini?** Open a new terminal, and load your `.env` file. It is in the main folder of the repository. The [main README](../../README.md#run-a-plain-python-script) shows the settings.

Mac or Linux:

```bash
set -a; source ../../.env; set +a
```

Windows (PowerShell):

```powershell
Get-Content ..\..\.env | Where-Object { $_ -match '^\s*[^#].*=' } | ForEach-Object { $k, $v = $_ -split '=', 2; Set-Item "Env:$($k.Trim())" $v.Trim() }
```

Never put the file `.env` on GitHub. Your key is inside.

Each of the four parts below starts in the folder `lesson_03_people_and_page`. The first `cd` takes you into the folder of the part, and you stay there until the part ends. Then go back with `cd ..`. `# Gemini` means: this command talks to Gemini.

The text after `#` is only a comment. On a Mac, the terminal does not know such comments at first. Type this once in each new terminal, and then you can copy the full lines:

```bash
setopt interactive_comments
```

## 1. Answer from documents

```bash
cd l010_documents

python invent.py              # Gemini. The same questions, without and with documents
python cut_400.py             # a cut after 400 characters goes through a rule
python measure.py             # Gemini. By words, by meaning, or both?
python similarity.py          # how close are two sections? Run measure.py first
python word_search.py         # what does the word search put in the first place?
python who_reads.py           # what does each model get to read?
python three_answers.py       # a good answer, an invented source, a wrong number
python honest.py              # Gemini. Twelve answers, eight honest gaps
```

**Is the library still fresh?** The library is a copy of your documents, with a list of numbers for each section. It is the file `staydesk/library.db`. `measure.py` makes it new each time.

1. Run `python fresh.py`. It says `fresh`.
2. In `documents/garden.md`, change `Rs 450` to `Rs 500`.
3. At the end of `documents/seaview.md`, add an empty line, then a line `## Gym`, then one sentence about a gym.
4. Run `python fresh.py` again. Now it finds both changes.
5. Take your two changes back.

The page with the guest review, which gives an order to the assistant, is only an example in the video. It is not in these files.

## 2. Hand over to a person

```bash
cd l011_handover

python both_sides.py                                      # Gemini. One chat, two sides
python form.py                                            # the form that the model gets
python count.py                                           # Gemini. 24 short chats
python roses.py                                           # Gemini. The missing one, three more times
python waiting.py                                         # who comes first, and who is late?
python alarm.py                                           # what the word list hears, and what not
python seen.py                                            # what the model would read
python -m pytest -v --no-header test_handover.py          # 11 tests
```

### The two holes, and the repair

**The files here are already repaired.** The first version of the file is in the folder `first_version`, so you can compare the two.

Do you want to see the two red tests? Go back to the first version for a moment:

```bash
cp staydesk/handover.py repaired.py                       # keep the good file
cp first_version/handover.py staydesk/handover.py
python -m pytest -v --no-header --tb=no test_two.py       # 2 failed
```

Now you can put the repair in yourself, as the video shows. Or take the good file back:

```bash
cp repaired.py staydesk/handover.py
python -m pytest -q --no-header test_two.py test_handover.py     # 13 passed
```

The line numbers in the video are from the first version. In the repaired file, some lines stand three or four lines lower.

## 3. A chat page with live answers

```bash
cd l012_chat
uvicorn app:app --port 8010          # Gemini. Stop it with Ctrl+C
```

- The page of the guest: <http://localhost:8010>
- The page of the front desk: <http://localhost:8010/desk>

More commands in this folder:

```bash
python eight_events.py               # eight events go in, four messages come out
python first_word.py                 # Gemini. Seconds until something happens
python -m pytest -v --no-header test_chat.py     # 7 tests
```

### The page without Gemini

You have no key? Start the page with a stand-in. It costs nothing:

```bash
uvicorn stand_in_app:app --port 8010
```

Write `book it`, and you get the two buttons. Write `I need a person`, and look at the page of the front desk: there is a ticket. To everything else, it says "Good morning", one word a second. It also says this after a booking and after a ticket, because it does not understand anything.

**What really travels to the page?** Keep the stand-in running, and open a second terminal:

```bash
U=http://localhost:8010
curl -s -c jar -o /dev/null $U/                  # open the page, keep the cookie
curl -s -N -i -b jar -H "Content-Type: application/json" -d '{"text":"hi"}' $U/say

# a guest leaves after 1.5 seconds, and comes back
curl -s -N -m 1.5 -b jar -H "Content-Type: application/json" -d '{"text":"will you finish?"}' $U/say
curl -s -b jar $U/history
rm jar
```

On Windows, use Git Bash for this block.

**A refusal that nobody sees.** Open the page in two tabs. Write a message in both tabs, but do not send them yet. Now press Send in the first tab, and at once in the second tab. You have three seconds. The second tab says: "The connection was lost. Please send it again." Look quickly: after some seconds, the page draws the whole chat again. The file `guest.js` already has the new line from the video. So the lines after it stand one line lower than in the first picture of this file. Delete the line with `answer.ok`, load both tabs again, and try once more. Now the second tab says nothing.

## 4. The gate for every change

These commands need no model:

```bash
cd l013_gate

python -m pytest -q tests --tb=no         # door 1: 26 passed
echo $?                                   # 0. On Windows: $LASTEXITCODE

python -m pytest -q tests -k refnud       # a typing mistake: no test runs
echo $?                                   # 5

python test_the_check.py                  # four answers, two checks
```

**Can the tests find a mistake?** Open `staydesk/booking.py`. In line 9, add `"maybe"` to the list `YES`. Run the first command again. One test is red, and the exit code is 1. Then take your change back.

The next commands talk to Gemini:

```bash
python gate.py --save                     # 27 chats. Keeps your own numbers in baseline.json
python gate.py                            # 27 chats. Compares with your numbers
python gate.py --only gym --tries 20      # 20 chats about one promise
```

The video compares with 2262 tokens and 4.6 seconds. Your computer and your day are different. So the first command makes your own `baseline.json`. It makes this file only when the gate is open. Is the gate closed? Then add `--show`, read the chats that failed, and run it again.

### The friendly sentence

In the video, the gate has two different checks for the gym. The first check is in `checks_old.py`, and the better one is in `checks.py`. First, take the old one:

```bash
cp checks.py better_checks.py                                          # keep the good file
cp checks_old.py checks.py
python gate.py changes/friendly.txt                                    # 24 chats
python gate.py changes/friendly.txt --only gym --tries 20 --show       # 20 chats. Read the failed ones
cp better_checks.py checks.py                                          # back to the better check
python gate.py changes/friendly.txt --only gym --tries 20              # 20 chats
```

### The nice detail

```bash
python gate.py changes/detail.txt                                      # 27 chats
python gate.py changes/detail.txt --only price --show                  # 6 chats
```

`checks.py` already has the last promise from the video, "adds nothing to the price". So the first command can also show you this line, and it can be red.

Gemini gives new words in every run. So your numbers can be different from the video.

## Try it yourself

1. Break one line of the code in `l013_gate/staydesk`. Which test gets red? If all stay green, you have found your next test.
2. Write one promise of your own in `checks.py`. Give it a name with a word that no other promise has, for example `wifi`. Then play it: `python gate.py --only wifi --tries 20`.
3. Give StayDesk two true nice details. Write them into the files in `l013_gate/documents`. Delete the file `staydesk/library.db`, if it is there, so that StayDesk builds a new one. Copy `changes/detail.txt` to a new file, and change the sentence, so that StayDesk uses only these details. For example: "Add one nice detail about the hotel to an answer. Take it only from the tool answering, never from your own knowledge." Then run the gate with your file. Do not use a word from the list `PRAISE` in `checks.py`, or the check stops a true detail, too.

## Clean up, and what it costs

Nothing runs in the cloud, so there is nothing to switch off there. Stop `uvicorn` with Ctrl+C.

If your key is a paid key, the Gemini commands cost a little. All of them together are about 230 short chats, or about 500,000 tokens. With the list prices of December 2026 for Gemini 3.5 Flash, that is between 1 and 5 dollars. This is calculated, not measured. Most of it comes from `gate.py`.

The scripts make small files: `try.db`, `gate.db`, `chats.db`, `staydesk/staydesk.db`, `staydesk/library.db` and some more. You can delete them at any time. If you delete `library.db`, StayDesk builds it again with Gemini.

## About the stand-in model

Some scripts use a stand-in model. It is a small piece of code that plays Gemini. It says only the lines that we wrote before. It needs no internet, and it costs nothing.

- You find it in `who_reads.py`, `seen.py`, `eight_events.py`, `stand_in_app.py` and in the tests.
- It tests our code. It does not show how Gemini behaves. For that, run the commands with `# Gemini`, or `gate.py`.
- `who_reads.py` and `eight_events.py` do not search. The sections are chosen by hand.
- `word_search.py`, `three_answers.py` and `who_reads.py` also work before you have a library. Then they read the documents directly.

## Good to know

- **The page of the front desk has no login.** Keep it on your own computer. Never put it on the internet like this.
- **Meera has to load her page again to see new words in an open ticket.** The ticket in the database is always fresh. But her page draws a ticket only when the list of tickets changes, so that it does not disturb her typing. Can you repair this in `desk.html`?
- StayDesk does not hide card numbers. What the guest writes also lands in the ticket.
- The word list for danger is short. It misses "I smell gas". See `alarm.py`.
- Between 22:00 and 8:00 in India, StayDesk promises: "Our people are back at 8 in the morning."
- `form.py`, `who_reads.py` and `eight_events.py` use inner parts of ADK 2.17.1. They can change in a later version.

## If something does not work

- **`No API key was provided`.** See "A key, or no key?" above. This also happens with the tests.
- **`API key not valid`.** You wrote `any-text`, and then you started a command that needs Gemini. Open a new terminal, and load your `.env` file.
- **`There is no library yet`.** Run `python measure.py` first. It needs Gemini.
- **`address already in use`.** Another server still runs on port 8010. Stop it, or take another number, for example `--port 8011`.
