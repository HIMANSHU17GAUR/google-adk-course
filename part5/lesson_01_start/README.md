# Part 5, video 1: From your laptop to real users

This video shows how a good demo agent breaks with real guests, how twelve questions find such failures early, and how to find your way in Google Cloud.

Watch the video: https://youtu.be/g36_r23kEOs

The agent is called **StayDesk**. It is the front desk assistant of two small hotels. The hotels and the guests are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`l001_welcome`](l001_welcome) | StayDesk, version zero. A lost chat, a room sold twice, and many guests at once | **Gemini** for `restart.py`, `last_room.py` and `rush.py`. **Nothing** for `where.py` and `gap.py` |
| [`l002_checklist`](l002_checklist) | A script that asks twelve questions about an agent folder. Small tests for a time limit, a plan B and a call limit | **Nothing** |
| [`l002_checklist/staydesk_later`](l002_checklist/staydesk_later) | A copy of a later StayDesk. Here you only read it and give it a score | **Nothing** |
| [`l004_access`](l004_access) | A script that asks Google Cloud what you may do. An example of an access policy | **Google Cloud.** The script only asks. It creates nothing |
| [`l005_billing`](l005_billing) | A script that guesses the price of the model | **Nothing** |

Part three of the video shows the Google Cloud Console and the tool `gcloud`. It has no folder. The commands are below.

"Nothing" means: no account, no key and no cost. You only need Python and the libraries.

## Set up

You need Python 3.11 or newer. Open a terminal in this folder (`lesson_01_start`).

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

`requirements.txt` is the list which you see in the video. The third library, `pydantic-settings`, is for the later StayDesk. The scripts of this video do not use it.

On a Mac, the terminal does not know comments (the text after `#`) at first. Type this once in each new terminal, and then you can copy full lines:

```bash
setopt interactive_comments
```

### Settings for Gemini

Only three scripts talk to Gemini: `restart.py`, `last_room.py` and `rush.py`. You can do all the others first.

The settings are in a file called `.env`, in the main folder of the repository. If you have no `.env` yet, copy `.env.example` in the main folder, and fill in your own values. Use **one** of these two ways:

```bash
# Way 1: a Gemini API key
GOOGLE_GENAI_USE_ENTERPRISE=FALSE
GOOGLE_API_KEY=your-key

# Way 2: your own Google Cloud project
GOOGLE_GENAI_USE_ENTERPRISE=TRUE
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=global
```

Way 2 also needs a sign-in. See "Sign in" below.

Then load the file into your terminal. Do this again in each new terminal.

Mac or Linux:

```bash
set -a; source ../../.env; set +a
```

Windows (PowerShell):

```powershell
Get-Content ..\..\.env | Where-Object { $_ -match '^\s*[^#].*=' } | ForEach-Object { $k, $v = $_ -split '=', 2; Set-Item "Env:$($k.Trim())" $v.Trim() }
```

Never put the file `.env` on GitHub. Your key is inside.

## The commands, in the order of the video

Each numbered part starts in the folder `lesson_01_start`. Stay in the same terminal until the end of the part.

The commands are written for Mac and Linux. Most of them are the same in Windows PowerShell. These are different:

| Mac or Linux | Windows PowerShell |
|---|---|
| `export NAME=value` | `$env:NAME = "value"` |
| `unset NAME` | `Remove-Item Env:NAME` |
| `echo $NAME` | `echo $env:NAME` |
| `2>/dev/null` | `2>$null` |
| `\` at the end of a line | Leave it out, and write the command in one line |
| `/tmp/name` | `$HOME\name` |
| `\| head -1` and `\| tail -1` | Leave it out |

### 1. Break StayDesk three times

**Try the agent in your browser.** This needs Gemini. Open the address that you see in the terminal. Stop the program with Ctrl+C.

```bash
cd l001_welcome
adk web .
```

**The lost chat.** This needs Gemini. The first command sends two messages to one running program. The second command asks the same question after a restart.

```bash
python restart.py together
python restart.py
```

**Where does ADK keep the chats?** This needs nothing. The first command asks for your laptop, the second one for Cloud Run.

```bash
python where.py
K_SERVICE=staydesk python where.py
```

`K_SERVICE=staydesk` only pretends that you are on Cloud Run. Nothing goes to the cloud. In Windows PowerShell, write it like this:

```powershell
$env:K_SERVICE = "staydesk"
python where.py
Remove-Item Env:K_SERVICE
```

**One room, two guests.** This needs Gemini. Two guests want the last room at the same moment, ten times.

```bash
python last_room.py 10
```

**How close together must two guests be?** This needs nothing.

```bash
python gap.py
```

**Many guests at once.** This needs Gemini. It sends 41 messages: for 1 guest, then for 10, then for 30.

```bash
python rush.py 1 10 30
```

Your answers and times will be different from the video. Perhaps you see no double booking in ten tries, or more than two. With `gap.py`, you see the mistake every time.

### 2. Twelve questions

**A time limit** (question 4). The script tries 30 milliseconds, 2 seconds, and no limit.

```bash
cd l002_checklist
python slow.py
```

**A plan B** (question 5). First without it, then with it.

```bash
python planb.py 2>/dev/null
python planb.py b 2>/dev/null
```

**A limit on model calls** (question 7). The agent must stop after ten calls.

```bash
python limit.py 2>/dev/null
```

**The score.** The first StayDesk gets 1 of 12. The folder with only a comment gets a yes for question 4. The later StayDesk gets 4 of 12.

```bash
python readiness.py ../l001_welcome
python readiness.py only_a_comment
python readiness.py staydesk_later
```

- `2>/dev/null` hides long error reports from ADK. The errors are part of the test.
- `slow.py` says `ReadTimeout` or `TimeoutError`. Both mean: the time was over.
- `time_limit.py` is the code from the screen. It only builds an agent, so it prints nothing.
- `readiness.py` only reads files. A yes is a sign. It is not a proof.

### 3. Two mistakes and two configurations with gcloud

You need the tool [gcloud](https://docs.cloud.google.com/sdk/docs/install-sdk). You do not need an account for this part.

The first line makes a separate settings folder for practice. So your real settings stay as they are.

```bash
export CLOUDSDK_CONFIG=/tmp/gcloud-practice
```

**Two mistakes, made on purpose.** The first command needs `services`, not `service`. The second one needs a project ID, not a name. Read the error messages.

```bash
gcloud run service list
gcloud config set project 'StayDesk Test'
```

**Two configurations.** Look for the word `True` in the list.

```bash
gcloud config set project staydesk-test
gcloud config configurations create staydesk-prod
gcloud config set project staydesk-prod
gcloud config configurations list
```

**Three answers to the same question.** The first answer comes from the configuration. The variable is stronger. The flag is the strongest.

```bash
gcloud config configurations activate default
gcloud config get project
export CLOUDSDK_CORE_PROJECT=from-variable
gcloud config get project
gcloud config get project --project from-flag
```

Then go back to your real settings. Do not forget this step.

```bash
unset CLOUDSDK_CONFIG CLOUDSDK_CORE_PROJECT
```

### 4. Sign in, and ask what you may do

From here on, you need a Google Cloud project. Write your own project ID where you see `YOUR_PROJECT_ID`.

**Sign in.** Do this once for each laptop. The first two commands are for the commands you type. The third one is for your Python code.

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud auth application-default login
```

This line should print nothing. If you see an old file name, remove the variable.

```bash
echo $GOOGLE_APPLICATION_CREDENTIALS
```

**Switch on the six APIs.** Do this once for each project. The project needs a billing account. Switching on an API costs nothing. Using the product can cost money.

```bash
gcloud services enable \
  aiplatform.googleapis.com run.googleapis.com \
  cloudbuild.googleapis.com artifactregistry.googleapis.com \
  secretmanager.googleapis.com logging.googleapis.com
```

Is Cloud Run on? Ask for its services. An empty list is normal.

```bash
gcloud run services list --region us-central1
```

**Ask before you try.** The script needs one more API, the Cloud Resource Manager API. It is not in the video, and it is off in a new project. Switch it on once, and wait a few minutes. It costs nothing.

```bash
gcloud services enable cloudresourcemanager.googleapis.com
```

Then run the script:

```bash
cd l004_access
python check_access.py
```

The script changes nothing.

If you see an error:

| You see | What to do |
|---|---|
| `DefaultCredentialsError` | You are not signed in for your code. Run `gcloud auth application-default login` |
| `Project: False` | The script found no project. Run `gcloud config set project YOUR_PROJECT_ID` |
| `403 Client Error` | Check the project ID first. Then look at the address in the message. With `cloudresourcemanager`, the API above is still off, or it needs some more minutes. With `serviceusage`, you may not read the list of APIs in this project |
| `403`, but the API is on | Perhaps your sign-in belongs to another project. Run `gcloud auth application-default set-quota-project YOUR_PROJECT_ID` |

You can also see the error from the video, "a laptop with no sign-in". Stay in the folder `l004_access`:

```bash
export CLOUDSDK_CONFIG=/tmp/new-laptop
python check_access.py 2>&1 | tail -1
unset CLOUDSDK_CONFIG
python check_access.py | head -1
```

`policy.yaml` is an example to read. **Do not load it into a project.** It would replace the whole list of who may do what, and you could lose your own access.

### 5. What will it cost?

```bash
cd l005_billing
python estimate.py
```

The two prices at the top of the file are list prices from December 2026, for Gemini 3.5 Flash. Check the [price page](https://cloud.google.com/gemini-enterprise-agent-platform/generative-ai/pricing), and change them if they are old. The script counts only the model. It does not count a server or a database.

## Try it yourself

These are the four tasks from the end of the video.

1. **Answer the twelve questions for an agent of your own.** This needs nothing. Start with the script, and give it the folder of your agent. Then write down your proof for each yes.

   ```bash
   cd l002_checklist
   python readiness.py path/to/your/agent
   ```

2. **Run `python check_access.py` in your own project.** See part 4 above.
3. **For each `NO` that you need, find the role that contains it.** The exact name of each permission is in the list `ACTIONS`, at the top of `check_access.py`. For example, "Read logs" is `logging.logEntries.list`. Search for this name in the [list of roles and permissions](https://docs.cloud.google.com/iam/docs/roles-permissions). Choose the smallest role that does the job.
4. **Create a budget with alerts only.** Do this in the Console, under Billing, as the video shows. Set one threshold to "forecasted".

## What does this lesson cost?

- The scripts that need nothing cost nothing.
- The Gemini scripts send 64 short messages, if you run each command above once. That should be less than one dollar. This is calculated from the numbers in `estimate.py`. It is not measured.
- `rush.py` sends many messages at once. If fewer guests get an answer than you asked for, you have probably reached a limit of Gemini. Try `python rush.py 1 5`.

## Clean up

This lesson creates no server and no database. So nothing goes on costing money.

- Keep the budget. You need it in the next videos.
- Keep the APIs on. Later videos use them.
- `adk web` saves your chats in a hidden folder. You can delete it, and the two practice folders. Run this in the folder `lesson_01_start`. In Windows, delete them in the File Explorer.

```bash
rm -rf l001_welcome/staydesk/.adk /tmp/gcloud-practice /tmp/new-laptop
```

Did you create a project only for this lesson, and you do not want to go on? Then you can give back the whole project. **This deletes everything inside it.** For 30 days, an owner can bring it back.

```bash
gcloud projects delete YOUR_PROJECT_ID
```

## Notes about the stand-ins

Three tests in `l002_checklist` do not use Gemini. They use a stand-in: a small piece of code that plays the model. So the tests are free, and you see the same result each time. Only the seconds change a little.

- `planb.py` has a model that is always broken.
- `limit.py` has a model that never stops. It always wants to use the tool again.
- `slow.py` starts a small server on your laptop. It answers after eight seconds, with an error. The text `not-a-key` in this file is not a real key.

A stand-in shows what **your code** does in a bad moment. It does not show what Gemini would say.

## If something does not work

- **`rush.py` ends with `no median for empty data`.** No guest got an answer. Run `python restart.py`. It shows the real error.
- **`No API key was provided`.** Your settings are not loaded in this terminal. See "Settings for Gemini".
- **`where.py` shows `InMemorySessionService` on your laptop.** Start it inside `l001_welcome`. It needs the folder `agents` next to it.
- **`staydesk_later` is only for reading here.** Do not run `build.sh` or `make_secret.sh`. They create things in Google Cloud, and that can cost money.
