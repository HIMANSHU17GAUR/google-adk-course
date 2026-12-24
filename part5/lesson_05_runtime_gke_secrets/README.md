# Part 5, video 5: Agent Runtime, GKE, secrets and your own page

In this video we look at two more homes for StayDesk, keep its passwords safe, and connect our own web page to the agent.

Watch the video: https://youtu.be/J0unGUhZ5ws

StayDesk is the assistant of two small hotels. The hotels, the guests and the bookings are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`l019_runtime`](l019_runtime) | StayDesk for Agent Runtime: one folder and one command. Two programs that talk to it | Google Cloud, small cost. `show_dockerfile.py` needs nothing |
| [`l020_gke`](l020_gke) | The files for GKE, to read. Three small pages that Kubernetes asks for | Nothing. We build no cluster |
| [`l021_secrets`](l021_secrets) | StayDesk with checked settings, a password from Secret Manager, and a lock for the front desk | Nothing on your laptop. Google Cloud, small cost, for the cloud part |
| [`env_trap`](env_trap) | A trap: the file `.env` replaces your whole list of settings | Nothing |
| [`pay_key`](pay_key) | A careless tool shows a key to the model. A careful tool does not | Nothing |
| [`l022_page`](l022_page) | Our own page, and the agent far away in Agent Runtime | Google Cloud, small cost. `silent_error.py` needs nothing |

"Nothing" means: no account, no key and no cost. You only need Python and the libraries.

## Set up

You need Python 3.11 or newer. The video uses Python 3.12. Open a terminal in this folder (`lesson_05_runtime_gke_secrets`).

Mac, Linux or Cloud Shell:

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

On a Mac, the terminal does not know comments (the text after `#`) at first. Type this once in each new terminal, and then you can copy full lines:

```bash
setopt interactive_comments
```

Some parts need a second terminal. Activate the environment there, too: use the second line again, in this folder.

Each block of commands that begins with `cd` starts in the folder `lesson_05_runtime_gke_secrets`. Parts with "(Google Cloud)" in the title need a project and cost a little. You can leave them out, and do all the others.

The commands below are for Mac, Linux and Cloud Shell. Cloud Shell is a terminal in your browser, inside the Google Cloud Console. On Windows, Cloud Shell is the easiest way.

The words after `#` are notes for you. On a Mac, type this once in each new terminal, so that it ignores them:

```bash
setopt interactivecomments
```

Some files start with a dot, for example `.env.example`. They are hidden. `ls -A` shows them.

### For the parts with Google Cloud

You need a Google Cloud project with billing. Do this once:

```bash
gcloud auth login
gcloud config set project your-project-id
gcloud config set run/region us-central1
gcloud auth application-default login
gcloud services enable aiplatform.googleapis.com storage.googleapis.com \
    logging.googleapis.com monitoring.googleapis.com cloudtrace.googleapis.com \
    telemetry.googleapis.com cloudresourcemanager.googleapis.com \
    secretmanager.googleapis.com iam.googleapis.com
```

Keep this order. The last sign-in is for the Python programs, and it remembers the project that you have set before.

## 1. Agent Runtime

### Try the move at home first

Only the folder `staydesk` travels. In `l021_secrets`, the hotel documents are next to this folder, and not inside. So copy only the folder to an empty place, and count the sections of the documents. This needs no Gemini. Any word is enough as the key.

```bash
mkdir -p /tmp/alone
cp -r l021_secrets/staydesk /tmp/alone/
cd /tmp/alone
GOOGLE_API_KEY=any-word python -c "from staydesk.library import sections; print(len(list(sections())), 'sections')"
cd -
rm -r /tmp/alone
```

You see `0 sections`. Do it again with `l019_runtime/staydesk`. There, the documents are inside, and you see `16 sections`.

The video asks the real search, `find`. That needs Gemini on Google Cloud. Without the documents, the error is "Empty instances".

### The settings, and the recipe that ADK writes

```bash
cd l019_runtime
cp staydesk/.env.example staydesk/.env     # two settings, no secrets
python show_dockerfile.py                  # sends nothing
cd ..
```

`show_dockerfile.py` shows the Dockerfile that ADK writes, and the files that travel. The last command in it is very long, because ADK puts a small Python program in front. The video leaves this out.

### Deploy it (Google Cloud)

```bash
cd l019_runtime
bash deploy.sh
```

This takes some minutes. At the end you see a number after `reasoningEngines/`. Write it down. In the commands below, `1234567890` stands for your number.

### Ask it (Google Cloud)

```bash
python ask.py 1234567890 "Can I bring my dog to Seaview?"
```

It prints the number of the chat. Use it for the next questions:

```bash
python ask.py 1234567890 "And how much is a double room there from 8 to 10 January?" --chat YOUR_CHAT
python ask.py 1234567890 "What did I ask you first?" --chat YOUR_CHAT
```

You see only the time, and no answer? Then the model had an error in the middle. This small program does not show it. Look into the logs of the agent in the Console. In part 4, our page does it better.

Ten guests at the same moment. This sends ten questions to Gemini:

```bash
python rush.py 1234567890 10
```

### What survives an update? (Google Cloud)

Start a second chat with an angry guest. Then write again in the same chat:

```bash
python ask.py 1234567890 "I want to talk to a person, now!"
python ask.py 1234567890 "Hello? Is somebody there?" --chat YOUR_SECOND_CHAT
```

Now make version two. Open `staydesk/agent.py`, and change "Three sentences at most" to "Two sentences at most". Deploy it with the number:

```bash
bash deploy.sh 1234567890
python ask.py 1234567890 "What did I ask you first?" --chat YOUR_CHAT
python ask.py 1234567890 "Hello? Is somebody there?" --chat YOUR_SECOND_CHAT
cd ..
```

The chats are still there. The ticket of the angry guest is gone, because it was in a file in the box.

Keep this agent for part 4. After that, delete it. See "Clean up".

## 2. GKE

We only read files here. Nothing goes to a cluster.

```bash
cd l020_gke
adk deploy gke --help          # the options. It deploys nothing
python show_manifest.py        # the manifest that ADK writes. It sends nothing
python try_pages.py            # opens /health, /ready and /metrics
cd ..
```

| File | What it is |
|---|---|
| `deployment.yaml` | The manifest from the video, written by ADK 2.17.1. `show_manifest.py` makes the same one. Only the date in the name of the image is different |
| `staydesk.yaml` | Our own example, with size, probes, a disruption budget and the rule for more copies |
| `app.py` | An example with the three pages that `staydesk.yaml` asks for. StayDesk does not have them yet |

Read `staydesk.yaml` together with the video:

| Lines | What they say |
|---|---|
| 18 to 23 | The badge and the size of one pod |
| 27 to 38 | The three probes |
| 40 to 48 | One pod stays while Google updates the machines |
| 50 to 68 | Where GKE finds the number of answers |
| 71 to 87 | The rule: ten answers for each pod |

Do not use this file for real guests. It is an example, and it was never sent to a real cluster. It has no service, no door, no settings and no secrets. The names are made up. Lines 50 to 68 need GKE version 1.37.

These are the two commands for the badge. They are an example, too, so do not run them: there is no cluster. `my-project` and `123456789012` stand for your own project and its number.

```bash
kubectl create serviceaccount staydesk --namespace hotel

gcloud projects add-iam-policy-binding my-project \
  --role=roles/aiplatform.user \
  --member=principal://iam.googleapis.com/projects/\
123456789012/locations/global/workloadIdentityPools/\
my-project.svc.id.goog/subject/ns/hotel/sa/staydesk \
  --condition=None
```

## 3. Settings and secrets

### The order of the settings

```bash
cd l021_secrets
cp .env.example .env
```

Open the new file `.env`, and write your own password, with at least 16 characters. It is only for your laptop. The video shows this example:

```text
STAGE=laptop
DESK_PASSWORD=only-for-my-laptop-2027
```

Never put the file `.env` on GitHub.

```bash
python -c "from settings import settings; print(settings.stage)"              # laptop
STAGE=test python -c "from settings import settings; print(settings.stage)"   # test
```

### Two mistakes

```bash
STAGE=liv python -c "import settings"
DESK_PASSWORD=hotel123 python -c "import settings"
cd ..
```

Both commands stop with an error. This is right. The error does not show the bad password.

### The password in Secret Manager (Google Cloud)

You need the service `staydesk`, the job `staydesk-visitor` and the shelf for the images from [video 4](../lesson_04_cloud_run). `YOUR_SHELF` is `us-central1-docker.pkg.dev/your-project-id/staydesk`.

```bash
cd l021_secrets
bash build.sh v9
gcloud run services update staydesk --image YOUR_SHELF/app:v9     # fails on purpose
gcloud run services logs read staydesk --limit=20                 # what is missing?
gcloud run revisions list --service staydesk                      # the old version still works
```

Now make a password that nobody sees:

```bash
bash make_secret.sh
```

The service gets its own account. This account may read this one secret, and it may use Gemini. Write your project instead of `my-project`:

```bash
WHO=staydesk-live@my-project.iam.gserviceaccount.com

gcloud iam service-accounts create staydesk-live

gcloud secrets add-iam-policy-binding staydesk-desk-password \
  --member="serviceAccount:$WHO" \
  --role=roles/secretmanager.secretAccessor

gcloud projects add-iam-policy-binding my-project \
  --member="serviceAccount:$WHO" \
  --role=roles/aiplatform.user --condition=None
```

Then, in the same terminal, deploy the service with its settings, the secret and the account:

```bash
gcloud run services update staydesk \
  --image YOUR_SHELF/app:v9 \
  --update-env-vars STAGE=test \
  --update-secrets DESK_PASSWORD=staydesk-desk-password:1 \
  --service-account=$WHO
cd ..
```

- The video does this in two steps: first the settings and the secret, then the account. In a new project, the first step can fail, because the normal account cannot read the secret. So here it is one step.
- The error says that the permission is missing? A new role needs a moment. Wait one minute, and try again.

### A trap on the way to Agent Runtime

```bash
cd env_trap
python trap.py
cd ..
```

ADK packs a small agent two times. First, a file `.env` is in its folder, and the payment key is lost. Then the file is one folder up, and the whole list arrives. Look at the list in `desk/.agent_engine_config.json`.

### Open every door without a password

```bash
cd l021_secrets
GOOGLE_API_KEY=any-word python every_door.py
```

You need the file `.env` from "The order of the settings". StayDesk wants a key when it starts, but this test never asks Gemini. So any word is enough.

The doors of the front desk say 401. The four help pages from the video are gone, because `app.py` already has the repair: `app = FastAPI(openapi_url=None)`. Do you want to see them? Change this line to `app = FastAPI()`, run the test again, and change it back.

You can also open the page. Without a real key, StayDesk cannot answer:

```bash
GOOGLE_API_KEY=any-word uvicorn app:app --port 8080
cd ..
```

Open http://localhost:8080/desk in your browser. Write any name, and your password. Stop the server with Ctrl+C.

### The visitor tries the doors (Google Cloud)

The visitor is `visit.py`. It runs as a job inside your network. The job also needs the password, and its account must be allowed to read it. You find your project number on the first page of the Console.

```bash
gcloud secrets add-iam-policy-binding staydesk-desk-password \
    --member=serviceAccount:YOUR_NUMBER-compute@developer.gserviceaccount.com \
    --role=roles/secretmanager.secretAccessor
gcloud run jobs update staydesk-visitor \
    --image YOUR_SHELF/app:v9 --args visit.py \
    --update-secrets DESK_PASSWORD=staydesk-desk-password:1
gcloud run jobs execute staydesk-visitor --wait
gcloud run jobs logs read staydesk-visitor --order=asc
```

### Does the model see the key?

```bash
cd pay_key
python search.py
cd ..
```

The payment company and the key are made up. No money moves.

### A new password (Google Cloud)

The visitor gets the new password first. The service still has the old one, so the right password gets a 401.

```bash
cd l021_secrets
bash make_secret.sh                                    # makes version 2
gcloud run jobs update staydesk-visitor \
    --update-secrets DESK_PASSWORD=staydesk-desk-password:2
gcloud run jobs execute staydesk-visitor --wait        # 401 for the right password
gcloud run services update staydesk \
    --update-secrets DESK_PASSWORD=staydesk-desk-password:2
gcloud run jobs execute staydesk-visitor --wait        # now 200
gcloud run jobs logs read staydesk-visitor --order=asc
gcloud secrets versions disable 1 --secret=staydesk-desk-password
cd ..
```

### Git remembers

Do this in an empty test folder, and not in your project:

```bash
mkdir /tmp/git_test && cd /tmp/git_test
git init -q
printf 'STAGE=test\nDESK_PASSWORD=only-for-my-laptop-2027\n' > .env
git add -f .env
git -c user.name=me -c user.email=me@example.com commit -qm "my settings"
git rm -q .env
git -c user.name=me -c user.email=me@example.com commit -qm "delete the password"
ls -A                        # the folder looks clean
git show HEAD~1:.env         # but the password is still there
cd -
rm -rf /tmp/git_test
```

## 4. Your own page

### The page and the real agent (Google Cloud)

You need the agent from part 1, and its number.

```bash
cd l022_page
export GOOGLE_CLOUD_PROJECT=your-project-id
export STAYDESK_NUMBER=1234567890
uvicorn app:app --port 8022
```

Open http://localhost:8022 in your browser, and ask for a room. Or use a second terminal, in the same folder:

```bash
python try_it.py "Can I bring my dog to Seaview?"
python try_it.py "Book seaview-double from 2027-01-08 to 2027-01-10 for Asha Rao, asha@example.com"
```

`try_it.py` says "Yes" by itself when StayDesk asks for the booking.

### Two pages, one guest (Google Cloud)

Keep the first page. Start a second one in a new terminal, in the same folder, with the same two `export` lines:

```bash
uvicorn app:app --port 8024
```

Then, in a third terminal, in the same folder:

```bash
python two_pages.py
```

Stop both pages with Ctrl+C. Then go back in each terminal with `cd ..`.

### The silent error

```bash
cd l022_page
python silent_error.py
cd ..
```

This needs no Google Cloud. It uses the real page. Only the far agent is a stand-in, and it breaks in the middle of the answer. The part "before" uses the old loop. The part "repaired" uses `far_agent.py`, with the two new lines from the video. It also prints the line of the log.

### Before the page goes online

The cookie in `app.py` is made for your laptop. For the internet, change it as the video says. This needs HTTPS, so do not use it on `localhost`:

```python
answer.set_cookie(
    "guest",
    secrets.token_urlsafe(24),
    httponly=True,
    secure=True,
    samesite="lax",
    max_age=7 * 24 * 60 * 60,  # one week
)
```

The eight situations at the end of the video have no code.

## Try it yourself

1. The check for the error code is already in `far_agent.py`. Delete the two lines `if event.error_code:` and `raise RuntimeError(event.error_code)`. Run `silent_error.py`. What does the guest get now? Then put the lines back.
2. Stop the page with Ctrl+C in the middle of a chat, and start it again. Is everything still there? Keep the browser open, because the cookie goes away with it.
3. Open the page in two different browsers, or in a normal and a private window. Can one see the chat of the other?
4. Write down for your own agent: the home, the reason, and the trap.
5. Finished? Delete the test agent.

Numbers 2 and 3 need the agent in Google Cloud, and the page from part 4.

## Clean up

These things can cost money: the agent in Agent Runtime and its stored chats, the questions to Gemini, the secret, and everything from video 4: the service, the job, the images and the builds.

Delete them when you are finished. You cannot undo this.

**The agent:** open the Gemini platform in the Console, then "Deployments". Click on the three dots at the end of the line, then "Delete". Its chats are deleted, too. So first save what you need.

**The rest.** Write your project instead of `my-project`:

```bash
gcloud run services delete staydesk
gcloud run jobs delete staydesk-visitor
gcloud secrets delete staydesk-desk-password
gcloud projects remove-iam-policy-binding my-project \
  --member="serviceAccount:staydesk-live@my-project.iam.gserviceaccount.com" \
  --role=roles/aiplatform.user --condition=None
gcloud iam service-accounts delete staydesk-live@my-project.iam.gserviceaccount.com
gcloud artifacts repositories delete staydesk --location=us-central1
```

Delete the service and the job before the secret, because they use it. The last command deletes all images on this shelf. [Video 4](../lesson_04_cloud_run) tells you more about the builds.

You did not make anything in GKE, so there is nothing to delete.

**On your laptop:** the files `.env` with your settings, and the small databases that the scripts made. Git ignores them all. In the folder `lesson_05_runtime_gke_secrets`:

```bash
rm -f l019_runtime/staydesk/.env l021_secrets/.env
find l019_runtime l021_secrets pay_key -name "*.db*" -delete
```

## About the stand-ins

Some scripts do not use Gemini or Google Cloud. A small program takes their place, and gives fixed answers. So they cost nothing, and they are the same each time.

| Script | What is not real |
|---|---|
| `l019_runtime/show_dockerfile.py` | Google Cloud. The project and the number are made up |
| `l020_gke/show_manifest.py` | The programs `gcloud` and `kubectl` |
| `env_trap/trap.py` | Google Cloud |
| `pay_key/search.py` | The model, and the payment company. The chat and the database are real |
| `l022_page/silent_error.py` | The far agent (`stand_in.py`). The page is real |

`ask.py`, `rush.py`, `try_it.py` and `two_pages.py` talk to the real agent. Your answers and seconds will be different from the video.

## Good to know

- **Do not use this StayDesk for real guests.** Bookings and tickets are in a file inside the box. After an update, they are gone.
- For StayDesk, today is always 5 January 2027. It sells rooms from 4 to 31 January 2027.
- `l021_secrets` is for Cloud Run. So the documents are next to the folder `staydesk`. `l019_runtime` is for Agent Runtime. So they are inside.
- `bookings.py` in `l021_secrets` is from video 4. This video does not use it.
- `visit.py` only works inside Google Cloud. On your laptop, there is no ticket for it.
- Prices, limits and Console pages are from December 2026. They can change. Look at the [price page](https://cloud.google.com/products/gemini-enterprise-agent-platform/pricing) before you decide.
- `handover.py` and `guest.js` already have the two repairs from video 3.
