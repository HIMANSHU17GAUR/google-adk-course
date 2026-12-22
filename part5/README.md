# Part 5: Production and Google Cloud

Code for **Part 5** of the free video course **"Google ADK: from zero to production AI agents"** on the YouTube channel **[Cloud Tech](https://www.youtube.com/@cloudtech2708)**.

One agent runs through every lesson: **StayDesk**, an assistant for a small, made-up hotel group. It answers questions, checks rooms and makes bookings. It starts on a laptop, with everything that is wrong with a laptop demo, and lesson by lesson it becomes something real guests could use.

- Built with **ADK 2.17.1** and **Gemini 3.5 Flash**.
- The hotels, guests and bookings are invented.
- Answers and timings change from run to run, so your numbers will differ from the videos.
- Watch Part 5: [Google ADK · Part 5: Production and Google Cloud](https://www.youtube.com/playlist?list=PLYgDk5vXCPwc). New modules are added as they are published.

## Module 1: start here

| Lesson | Folder | What it does | Cloud needed? |
|---|---|---|---|
| 1. From your laptop to real users | [`l001_welcome`](m01_start/l001_welcome) | Shows three failures: a forgotten conversation, a double booking, a slow rush | Gemini only |
| 2. Demo or production? Twelve differences | [`l002_checklist`](m01_start/l002_checklist) | Scores an agent folder against twelve production questions | No |
| 3. Google Cloud Console from zero | none | Six Console screens, explained click by click | Console only |
| 4. APIs, roles and signing in | [`l004_access`](m01_start/l004_access) | Tells you what you are allowed to do before you deploy. Read-only | Yes, free |
| 5. Billing, budgets and alerts | [`l005_billing`](m01_start/l005_billing) | Estimates what an agent costs, from measured tokens | No |

## Set up

From the repository root, in the same virtual environment as the other parts:

```bash
pip install -r part5/requirements.txt
```

Load your `.env` into the terminal as the main README shows under [Run a plain Python script](../README.md#run-a-plain-python-script).

## Run the scripts

```bash
cd part5/m01_start/l001_welcome
python restart.py together   # two messages to one running program
python restart.py            # the same question after a restart
python last_room.py 10       # two guests, one room, ten tries
python rush.py 1 10 30       # makes 41 requests to the model

cd ../l002_checklist
python readiness.py ../l001_welcome      # or the folder of your own agent

cd ../l004_access
gcloud auth application-default login    # once per laptop
export GOOGLE_CLOUD_PROJECT=your-project-id
python check_access.py

cd ../l005_billing
python estimate.py
```

`estimate.py` holds list prices from when the lesson was recorded (December 2026). Check the [pricing page](https://cloud.google.com/vertex-ai/generative-ai/pricing) and change the two numbers at the top.
