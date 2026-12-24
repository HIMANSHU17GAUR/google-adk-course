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
| [1. From your laptop to real users](https://youtu.be/bFe_B97d6fE) | [`l001_welcome`](m01_start/l001_welcome) | Shows three failures: a forgotten conversation, a double booking, a slow rush | Gemini only |
| [2. Demo or production? Twelve differences](https://youtu.be/Pe7kC7K6ZjA) | [`l002_checklist`](m01_start/l002_checklist) | Scores an agent folder against twelve production questions | No |
| [3. Google Cloud Console from zero](https://youtu.be/67fPIBWho-o) | none | Six Console screens, explained click by click | Console only |
| [4. APIs, roles and signing in](https://youtu.be/xZ3pZ5cT5s0) | [`l004_access`](m01_start/l004_access) | Tells you what you are allowed to do before you deploy. Read-only | Yes, free |
| [5. Billing, budgets and alerts](https://youtu.be/W3arNk0ApaI) | [`l005_billing`](m01_start/l005_billing) | Estimates what an agent costs, from measured tokens | No |

## Module 2: build the hotel agent

| Lesson | Folder | What it does | Cloud needed? |
|---|---|---|---|
| [6. From a hotel's needs to a design](https://youtu.be/kcW8rzU0-YU) | [`l006_design`](m02_build/l006_design) | Counts one day of guest requests and checks a one-page design for holes | No |
| [7. The data: rooms, bookings and guests](https://youtu.be/Xi8Ogefl7A8) | [`l007_data`](m02_build/l007_data) | Five SQLite tables that refuse wrong bookings | No |
| [8. Booking tools that cannot double-book](https://youtu.be/2Fl1QQ7wmKY) | [`l008_tools`](m02_build/l008_tools) | Booking tools that hold under 20 guests at once, with tests | No |
| [9. The agent team and the booking workflow](https://youtu.be/Q9iwxBF98XM) | [`l009_team`](m02_build/l009_team) | An agent that talks and a workflow that books, with a measured comparison and tests | Gemini only |
| [10. Answering from hotel documents](https://youtu.be/dKcRz5872gY) | [`l010_documents`](m02_build/l010_documents) | Finds the right section, answers with its source, and says when it does not know | Gemini only |
| [11. Handing over to a person](https://youtu.be/k3WEY50wKcU) | [`l011_handover`](m02_build/l011_handover) | Calls a person, writes a ticket, and stays quiet until the person is finished | Gemini only |
| [12. A chat page with live answers](https://youtu.be/4PxJ2FzOxAY) | [`l012_chat`](m02_build/l012_chat) | A small web server, a page for guests and a page for the front desk | Gemini only |
| [13. The gate that every change must pass](https://youtu.be/1WMYs82L5h4) | [`l013_gate`](m02_build/l013_gate) | One command that checks the code, real chats, time and cost | Gemini only |

## Module 3: put it in the cloud

| Lesson | Folder | What it does | Cloud needed? |
|---|---|---|---|
| [14. Where should your agent live?](https://youtu.be/2PPWq-_fcS0) | [`l014_where`](m03_deploy/l014_where) | Compares what the choices cost for your own numbers | No |
| [15. Containers from zero](https://youtu.be/COOSNfx_KxI) | [`l015_container`](m03_deploy/l015_container) | Puts StayDesk in a container that runs the same everywhere | Docker on your computer |
| [16. Your image in Google Cloud](https://youtu.be/8Kpa0EBl0RQ) | [`l016_image`](m03_deploy/l016_image) | Builds in the cloud, stores the image and scans it | Yes, small cost |
| [17. Deploy to Cloud Run, click by click](https://youtu.be/NvCUc9V-Fp8) | [`l017_cloudrun`](m03_deploy/l017_cloudrun) | Runs StayDesk behind two locked doors, and tests it with a visitor from inside | Yes, small cost |
| [18. Every Cloud Run setting, explained](https://youtu.be/QGm7Z_3wrAc) | [`l018_settings`](m03_deploy/l018_settings) | Measures the slow first visit, and many guests at once | Yes, small cost |
| [19. Agent Runtime, and a tour of the Console](https://youtu.be/EHH9G1OVgsw) | [`l019_runtime`](m03_deploy/l019_runtime) | Deploys the same agent with one command, then tests what survives an update. Needs `pip install "google-cloud-aiplatform[agent_engines]>=2.2,<3"` | Yes, small cost |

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

### Module 2

```bash
cd part5/m02_build/l006_design       # from the repository root
python make_log.py                   # invents one day at the front desk
python sort_needs.py
python check_design.py first_draft.yaml
python check_design.py design.yaml

cd ../l007_data
python hotel_db.py                   # creates demo.db
python refuses.py
python two_ways.py

cd ../l008_tools
python race.py careless 20           # results change from run to run
python race.py tools 20
python twice.py
python -m pytest -q
```

Lessons 6 to 8 make no model calls. From lesson 9 on, StayDesk talks to Gemini. Lesson 12 has a page for the front desk without a login: keep it on your own computer.

```bash
cd part5/m02_build/l009_team         # from the repository root
python chat.py                       # one guest, from question to booking
python count.py 5                    # 45 short chats with the model
python -m pytest -q                  # no model

cd ../l010_documents
python measure.py                    # three ways to search, compared
python invent.py                     # without and with documents
python honest.py                     # twenty questions

cd ../l011_handover
python both_sides.py                 # one chat, two sides
python count.py                      # 24 short chats with the model
python -m pytest -q                  # no model

cd ../l012_chat
uvicorn app:app --port 8010          # then open http://localhost:8010
python first_word.py                 # seconds until something happens
python -m pytest -q                  # no model

cd ../l013_gate
python gate.py --save                # 27 short chats with the model
python gate.py changes/detail.txt
python gate.py changes/detail.txt --only price --show
```

Lessons 14 and 15 need no cloud. Lesson 15 needs [Docker](https://docs.docker.com/get-docker/). Lesson 16 builds in your own Google Cloud project, so it can cost a little.

```bash
cd part5/m03_deploy/l014_where       # from the repository root
python cost.py                       # prices for one month

cd ../l015_container
docker build -t staydesk .           # pack the box

cd ../l016_image
bash build.sh v1                     # needs a shelf called "staydesk", see the video

cd ../l017_cloudrun
bash build.sh v5                     # the same box, plus visit.py
```

Lesson 17 needs a Cloud Run service. The video shows every click, and how `visit.py` runs as a Cloud Run job. `measure.py` from lesson 18 runs in the same way. Delete the service and the job when you are finished.

`estimate.py` holds list prices from when the lesson was recorded (December 2026). Check the [pricing page](https://cloud.google.com/vertex-ai/generative-ai/pricing) and change the two numbers at the top.
