# Incident Agent: from an empty folder to Gemini Enterprise

It is Friday evening. Customers cannot pay. This agent finds out why, opens
an incident, and takes the broken service back to the last good version.
But only after a person has approved it.

You build it with Google ADK, try it in ADK Web, send it to Agent Runtime,
and your colleagues use it in Gemini Enterprise.

Watch the video, every step explained: https://youtu.be/EyAF_1S5ntg (32 min)

## What is in this folder

| File | Why it is here |
|---|---|
| `incident_agent/agent.py` | The three agents: a manager and two specialists |
| `incident_agent/read_tools.py` | Tools that only look: services, errors, deployments |
| `incident_agent/write_tools.py` | Tools that change something, with the lock for approval |
| `incident_agent/warehouse.py` | The only place that talks to BigQuery |
| `incident_agent/__init__.py` | Makes the folder a Python package |
| `incident_agent/.env.example` | Your settings. You copy it to `.env` |
| `incident_agent/requirements.txt` | What Agent Runtime must install |
| `data/setup.sql` | Four small tables with a ready story |
| `stages/` | The steps of the video: one tool, three tools, no lock, company rule |
| `make_it_yours/runbooks.sql` | One more table, for the last chapter |

## 1. Before you start

Get the code:

```bash skip
git clone https://github.com/HIMANSHU17GAUR/google-adk-course
cd google-adk-course/hands_on/incident-agent
```

You need Python 3.11 or newer, the [gcloud CLI](https://cloud.google.com/sdk/docs/install),
and a Google Cloud project with billing.

Log in two times. The first login is for the `gcloud` command. The second one
is for your Python code.

```bash skip
gcloud auth login
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
```

Switch on the services that we use:

```bash
gcloud services enable aiplatform.googleapis.com bigquery.googleapis.com discoveryengine.googleapis.com
```

## 2. Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r incident_agent/requirements.txt
adk --version
```

## 3. Your settings

```bash
PROJECT=$(gcloud config get-value project)
sed "s/your-project-id/$PROJECT/" incident_agent/.env.example > incident_agent/.env
```

## 4. The sample data

```bash
bq query --use_legacy_sql=false < data/setup.sql
```

Check it. `payments-api` must have 40 errors:

```bash
bq query --use_legacy_sql=false "SELECT service, severity, COUNT(*) AS n FROM it_ops.logs GROUP BY service, severity"
```

The errors are always from the last hour. If you come back tomorrow, run
`setup.sql` again.

## 5. Try it on your computer

```bash skip
adk web
```

Open http://localhost:8000, choose `incident_agent`, and write:

1. `Customers cannot pay in the web shop. What is going on?`
2. `Open an incident and take payments-api back to the last good version`
3. `yes, do it` (this must be refused)
4. `approve CHG-1234` (use the number that the agent gave you)

Or without a browser:

```bash
printf 'Customers cannot pay in the web shop. What is going on?\nexit\n' | adk run incident_agent
```

### The steps of the video

In the video, the agent grows step by step. You can start each step. They need
your settings one folder higher, so copy them once:

```bash
cp incident_agent/.env .env
```

```bash skip
adk web stages/1_one_tool       # guesses the names of the services
adk web stages/2_three_tools    # finds the real cause
adk web stages/3_no_lock        # changes production without asking!
adk web                         # the finished agent, with three agents and the lock
```

After a rollback, run `setup.sql` again. Then the story starts from the beginning.

Look at the result in BigQuery:

```bash
bq query --use_legacy_sql=false "SELECT time, version, note FROM it_ops.deployments WHERE service = 'payments-api' ORDER BY time DESC"
```

## 6. Send it to Agent Runtime

This needs about three minutes.

```bash
adk deploy agent_engine --project=$PROJECT --region=us-central1 --display_name="Incident Agent" incident_agent
```

At the end you see a path like
`projects/123/locations/us-central1/reasoningEngines/456`. Keep it for step 7.

In the cloud, the agent does not use your login. It has its own account. If it
answers with an error 403 from BigQuery, give this account two roles:

```bash skip
NUMBER=$(gcloud projects describe $PROJECT --format="value(projectNumber)")
AGENT="serviceAccount:service-$NUMBER@gcp-sa-aiplatform-re.iam.gserviceaccount.com"
gcloud projects add-iam-policy-binding $PROJECT --member=$AGENT --role=roles/bigquery.jobUser
gcloud projects add-iam-policy-binding $PROJECT --member=$AGENT --role=roles/bigquery.dataEditor
```

For real data, give `dataEditor` only for the one dataset, not for the project.

## 7. Use it in Gemini Enterprise

1. Console, **Gemini Enterprise**, **Create app**. Name: `IT Help Desk`.
2. In the app: **Agents**, **Add agent**, **Custom agent via Agent Runtime**, **Add**.
3. **Skip** the authorization. Our agent uses its own account.
4. Name, description, and the path from step 6. **Create**.
5. Open the agent, **User permissions**, **Add user**, your email, role **Agent User**.
   Without this step, nobody can see the agent.
6. App **Overview**, open the web app link, **Agents**, **From your organization**.
   A new agent can need a minute before it appears.

## 8. Delete everything

```bash skip
bq rm -r -f it_ops
```

Then delete the agent and the app in Gemini Enterprise, and the agent on the
Agent Runtime page in the Console.

## If something fails

| You see | Reason | Do this |
|---|---|---|
| `adk: command not found` | The virtual environment is not active | `source .venv/bin/activate` |
| `Could not find default credentials` | The second login is missing | `gcloud auth application-default login` |
| `SERVICE_DISABLED` | A service is not switched on | Run step 1 again, or open the link in the error |
| `Dataset ... it_ops was not found` | No sample data yet, or another project | Step 4, and check `GOOGLE_CLOUD_PROJECT` in `.env` |
| The agent finds no errors | The sample data is older than one hour | Run step 4 again |
| 403 from BigQuery, only in the cloud | The account of the agent has no roles | The two roles in step 6 |
| Registered, but not visible in Gemini Enterprise | No user permission | Step 7, point 5 |

## Make it yours

The folder `stages/5_company_rule` shows it with one table, one tool, and one
line in the instruction. The agent then knows a rule that only this company has:
call the finance team before you take payments back.

```bash skip
bq query --use_legacy_sql=false < make_it_yours/runbooks.sql
adk web stages/5_company_rule
```

Update the agent in the cloud. With `--agent_engine_id`, you do not get a second
agent, and Gemini Enterprise uses the new version without a new registration:

```bash skip
cp stages/5_company_rule/incident_agent/*.py incident_agent/
adk deploy agent_engine --project=$PROJECT --region=us-central1 --agent_engine_id=YOUR_NUMBER incident_agent
```

Then use your own tables: change the SQL texts in `read_tools.py`. For a real
rollback, call your own pipeline in `run_rollback`, in the place of the `INSERT`.
Keep the lock above it.
