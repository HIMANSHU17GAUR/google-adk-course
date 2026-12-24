# Part 5, video 4: Into a box, and into the cloud

In this video we choose a home for StayDesk, pack it into a container, deploy it to Cloud Run, and measure the main settings.

Watch the video: https://youtu.be/ju83LCNUDhY

StayDesk is the assistant of two small hotels. The hotels, the guests and the bookings are invented.

## The folders

| Folder | What it shows | Needs |
|---|---|---|
| [`l014_where`](l014_where) | What the homes cost in one month. An example of a written decision | Nothing |
| [`l015_container`](l015_container) | StayDesk in a container on your laptop. A good Dockerfile and a bad one | Docker. Gemini only for real answers |
| [`l017_cloudrun`](l017_cloudrun) | StayDesk for Cloud Run. The build in the cloud, and a visitor who tests the service | Google Cloud, small cost |
| [`l018_settings`](l018_settings) | The same StayDesk, plus a program that measures it with many guests | Google Cloud, small cost |
| [`health_checks`](health_checks) | Two small pages for the health checks. StayDesk does not have them yet | Nothing |

"Nothing" means: no account, no key and no cost. You only need Python and the libraries.

## Set up

You need Python 3.11 or newer. The video uses Python 3.12. Open a terminal in this folder (`lesson_04_cloud_run`). Each part below starts here.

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

The commands below are for Mac, Linux and Cloud Shell. Cloud Shell is a terminal in your browser, inside the Google Cloud Console. It already has Docker and `gcloud`. On Windows, it is the easiest way for parts 2 to 4.

The words after `#` are notes for you. On a Mac, type this once in each new terminal, so that it ignores them:

```bash
setopt interactivecomments
```

## 1. Where should your agent live?

```bash
adk deploy --help          # the homes that ADK knows. It deploys nothing
cd l014_where
python cost.py             # one month, in dollars, for three hotels
cd ..
```

- Change the numbers in `cost.py` to your own: `SECONDS`, `TOKENS` and `DAYS`.
- The prices are list prices from December 2026. Look at the [Cloud Run prices](https://cloud.google.com/run/pricing) before you decide.
- `decision.yaml` is an example of a written decision. Copy it, and write your own.

## 2. Containers from zero

You need [Docker](https://docs.docker.com/get-docker/), or Cloud Shell.

### The key

Make a file with the name `.env` in the folder `l015_container`. It has one line, without quotes:

```text
GOOGLE_API_KEY=your-key
```

You have no key? Write any word. The page then opens, but StayDesk cannot answer. All other commands of this part work.

Never put the file `.env` on GitHub.

### Pack the box

```bash
cd l015_container
docker build -t staydesk .                     # the first build is slow
echo "/* a new line */" >> style.css           # a small change
docker build -t staydesk .                     # the second build is fast
```

The yellow warning about `CMD` is normal. The video explains it. This is the other way to write the last line:

```dockerfile
# Our way: a shell for $PORT, and exec
CMD exec uvicorn app:app --host 0.0.0.0 --port $PORT

# The other way: a list, without a shell
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
```

### The first try, with five big mistakes

```bash
docker build -q -f first_try.Dockerfile -t first_try .
echo "/* a new line */" >> style.css
time docker build -q -f first_try.Dockerfile -t first_try .
echo "/* one more */" >> style.css
time docker build -q -t staydesk .
docker images | grep -E "SIZE|staydesk|first"
docker history first_try | head -4 | cut -c1-100     # the key is in the box
```

The key in `first_try.Dockerfile` is made up. The `echo` lines add comments to `style.css`. You can delete them later.

### Open the box

```bash
docker run --rm staydesk 2>&1 | tail -2        # no settings: it stops at once
```

```bash
docker run -d \
  --name desk \
  -p 8080:8080 \
  --env-file .env \
  staydesk
```

Wait a few seconds. Then open http://localhost:8080 in your browser. In Cloud Shell, click "Web Preview", then "Preview on port 8080". Or go on in the terminal:

```bash
curl -s localhost:8080 | head -5
docker exec desk whoami                        # guide, and not root
docker exec desk touch /app/new.py             # permission denied
```

### Asha is gone

```bash
docker exec desk python bookings.py add Asha
docker rm -f desk                              # throws the box away
docker run -d --name desk --env-file .env staydesk
docker exec desk python bookings.py            # the list is empty
docker rm -f desk
cd ..
```

If a command fails right after `docker run`, wait a few seconds and try again.

A volume keeps the data on your laptop. Add `-v staydesk-data:/data` to `docker run`, and do the test again.

### Without Docker

You can also start StayDesk without a box. Then you do not see the containers, but you see the page:

```bash
cd l015_container
export GOOGLE_API_KEY=your-key
uvicorn app:app --port 8080
cd ..
```

Stop the server with Ctrl+C.

## 3. The image in Google Cloud, and the first deployment

You need a Google Cloud project with billing. This part costs a little. See "Clean up" at the end.

```bash
gcloud auth login
gcloud config set project your-project-id
gcloud config set run/region us-central1
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
    artifactregistry.googleapis.com aiplatform.googleapis.com \
    compute.googleapis.com
```

### The shelf

The video makes the shelf in the Console: Artifact Registry, "Create repository". Name `staydesk`, format Docker, region `us-central1`. This command makes the same shelf:

```bash
gcloud artifacts repositories create staydesk \
    --repository-format=docker --location=us-central1
```

The security scan has its own switch and its own price: 26 cents for each new image (December 2026).

### What travels to Google?

This test makes an empty `.env` and an empty database. It sends nothing. Do it only when you have no `.env` in this folder.

```bash
cd l017_cloudrun
touch .env test.db
gcloud meta list-files-for-upload | grep -E "env|db$|Dockerfile"
mv .gcloudignore off.txt                       # without the second list
gcloud meta list-files-for-upload | grep -E "env|db$|Dockerfile"
mv off.txt .gcloudignore                       # put it back
rm .env test.db
```

The first time, you see only the two Dockerfiles. The second time, `.env` and `test.db` are there, too.

### Build

```bash
bash build.sh v5
cd ..
```

The video builds five versions, one after the other:

| Version | What is new |
|---|---|
| v1 | The box from part 2, with Python 3.12 |
| v2 | It removes pip in a new layer. This does not help |
| v3 | It starts from Python 3.13 |
| v4 | It has the visitor, `visit.py` |
| v5 | It has a fixed version of `google-genai` in `requirements.txt` |

The folder `l017_cloudrun` is version five. So one build is enough.

The build says "permission denied"? Then its service account needs three roles: Storage Object User, Artifact Registry Writer and Logs Writer.

### The form of Cloud Run

Open Cloud Run in the Console, then "Services", then "Deploy container". These are the choices of the video:

| Field | Value |
|---|---|
| Image | `us-central1-docker.pkg.dev/your-project-id/staydesk/app:v5` |
| Service name | `staydesk` |
| Region | `us-central1` |
| Authentication | Require authentication |
| Port | `8080` |
| Variable `GOOGLE_GENAI_USE_ENTERPRISE` | `TRUE` |
| Variable `GOOGLE_CLOUD_LOCATION` | `global` |
| Variable `GOOGLE_CLOUD_PROJECT` | your project id |
| Memory and CPU | 1 GiB and 1 |
| Instances | minimum 0, maximum 1 |
| Ingress | Internal |
| Network | Connect to a VPC, your network and subnet, all traffic |

- Do not choose public access. The page of the front desk has no login yet.
- The service account of the service must be allowed to use Gemini. The role `roles/aiplatform.user` is enough.
- The subnet needs "Private Google Access". Without it, StayDesk cannot reach Gemini. In a company, ask the network team. In your own project, this command switches it on:

```bash
gcloud compute networks subnets update YOUR_SUBNET \
    --region us-central1 --enable-private-ip-google-access
```

### Knock from your laptop

```bash
curl -s -o /dev/null -w "%{http_code}\n" \
    -H "Authorization: Bearer $(gcloud auth print-identity-token)" YOUR_URL
```

`YOUR_URL` is the address of your service. The answer is 404, because the ingress is internal.

### The visitor

The visitor is `visit.py`. It runs as a Cloud Run job inside your network. First, make the job. Write your own names:

```bash
gcloud run jobs create staydesk-visitor \
    --image YOUR_SHELF/app:v5 \
    --command python --args visit.py \
    --set-env-vars STAYDESK_URL=YOUR_URL \
    --network YOUR_NETWORK --subnet YOUR_SUBNET \
    --vpc-egress all-traffic
```

`YOUR_SHELF` is `us-central1-docker.pkg.dev/your-project-id/staydesk`. The video shows version `v4` here, because it finds the error first.

The job needs the role Cloud Run Invoker. This gives it to the normal account of the job. You find your project number on the first page of the Console.

```bash
gcloud run services add-iam-policy-binding staydesk \
    --member=serviceAccount:YOUR_NUMBER-compute@developer.gserviceaccount.com \
    --role=roles/run.invoker
```

Then start the visitor, and read what it saw:

```bash
gcloud run jobs execute \
    staydesk-visitor --wait
gcloud run jobs logs read staydesk-visitor --limit=30
gcloud run services logs read staydesk --limit=20
```

The newest lines are at the end. Some lines come from Cloud Run, and not from the visitor.

- `visit.py` and `measure.py` only work inside Google Cloud. On your laptop, there is no ticket for them.
- Which versions does ADK allow? This command needs no cloud: `python -c "from importlib.metadata import requires; print(requires('google-adk'))"`. Look for `google-genai`.

## 4. The settings, measured

### Many guests at once

`measure.py` is only in `l018_settings`. So build one more image. Then give it to the job. The service can stay as it is.

```bash
cd l018_settings
bash build.sh v6
cd ..
gcloud run jobs update staydesk-visitor \
    --image YOUR_SHELF/app:v6 --args measure.py
gcloud run jobs execute staydesk-visitor --args measure.py,1 --wait    # one guest
gcloud run jobs execute staydesk-visitor --wait                        # 1, 5 and 10 guests
gcloud run jobs logs read staydesk-visitor --limit=30
```

The last run sends 16 questions to Gemini.

Now break it on purpose. Allow only one guest for each copy, measure, and repair it:

```bash
gcloud run services update staydesk --concurrency 1
gcloud run jobs execute staydesk-visitor --wait
gcloud run jobs logs read staydesk-visitor --limit=30
gcloud run services update staydesk --concurrency 80
```

### Two pages for the health checks

```bash
cd health_checks
python try_pages.py              # asks both pages, without and with a database
uvicorn pages:app --port 8081    # then open http://localhost:8081/ready
cd ..
```

Stop the server with Ctrl+C.

### Change it, and measure again

```bash
gcloud run services update staydesk \
    --memory 512Mi --timeout 60
gcloud run jobs execute staydesk-visitor --wait
gcloud run jobs logs read staydesk-visitor --limit=30
```

Your seconds will be different from the video.

## Try it yourself

1. Open your service in the Console, then "Observability", then "Metrics". How full is the memory?
2. Run `measure.py` with 1, 5 and 10 guests. Each question costs money, so start with one guest.
3. Wait 20 minutes. Run it again with one guest, and look at the line "first visit". May your agent sleep?

You need Google Cloud for all three. Before number 2, the job needs the image `v6` from part 4. Then these are the commands:

```bash
gcloud run jobs execute staydesk-visitor --args measure.py,1 --wait
gcloud run jobs execute staydesk-visitor --args measure.py,1,5,10 --wait
gcloud run jobs logs read staydesk-visitor --limit=30
```

## Clean up

These things can cost money: the images on the shelf, the security scan, the builds, the service, the job, the logs, and the questions to Gemini. A service with minimum 0 costs nothing for the machine while it sleeps.

Delete everything when you are finished. You cannot undo this.

```bash
gcloud run services delete staydesk
gcloud run jobs delete staydesk-visitor
gcloud artifacts repositories delete staydesk --location=us-central1
```

The last command deletes all images on this shelf. Cloud Build also keeps your packed folders in a bucket. Its name ends with `_cloudbuild`. Open Cloud Storage in the Console, and delete the folder `source` there. Do this only when nobody else builds in this project.

Did you switch on "Private Google Access" only for this lesson? The same command with `--no-enable-private-ip-google-access` switches it off.

On your laptop:

```bash
docker rm -f desk
docker rmi staydesk first_try
docker volume rm staydesk-data    # only if you made it
```

## About the stand-in model

This lesson has no stand-in model. StayDesk always uses Gemini for its answers. The scripts `cost.py`, `bookings.py` and `try_pages.py` do not ask a model.

`bookings.py` still needs a key in the settings, because it loads StayDesk. Any word is enough.

## Good to know

- **Do not use this StayDesk for real guests.** The bookings are in a file inside the box. When the copy stops, they are gone.
- For StayDesk, today is always 5 January 2027. It sells rooms from 4 to 31 January 2027.
- `l015_container` uses Python 3.12, and the two cloud folders use Python 3.13. Part 3 of the video tells you why.
- The video finds out in part 3 that `google-genai` needs a fixed version. Here, `l015_container` has this repair from the start.
- `requirements.txt` fixes only two versions. For a real product, fix all of them. `pip freeze` prints the list.
- In `.dockerignore`, a name counts only in the top folder. If you start StayDesk without Docker, it makes `.db` files in the folder `staydesk`. Delete them before you build. Or write `**/*.db` into the list.
- `handover.py` and `guest.js` already have the two repairs from video 3.
