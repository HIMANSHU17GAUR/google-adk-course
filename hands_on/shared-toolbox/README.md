# One toolbox for all your AI agents

Hands-on session 2 of the Google ADK course. You build **one MCP server** with three tools, and **two ADK agents** that share it. Then one word in the data changes, both agents go blind, and one repaired line helps both.

Video: follows soon on the YouTube channel [Cloud Tech](https://www.youtube.com/@cloudtech2708) · Session 1: [incident-agent](../incident-agent)

```text
incident_agent  \
                 >  IT toolbox (MCP, port 8080)  ->  BigQuery (dataset it_ops)
support_agent   /
```

## What is in this folder

| Folder | What it is | Part of the video |
|---|---|---|
| `why_not_copy/` | Two teams with a copied tool. One copy is out of date | 1 |
| `data/` | `setup.sql` makes the example tables. `new_word.sql` changes one word | 2 and 7 |
| `toolbox_server/` | The toolbox. `server.py` has the tools, `warehouse.py` talks to BigQuery | 3 |
| `agents/` | Two agents. `agent.py` is the work plan, `toolbox.py` is the connection | 5 and 6 |

## What you need

- Python 3.11 or newer, and Node.js 22.23 or newer, or 24 (only for the MCP Inspector)
- The [gcloud command line](https://cloud.google.com/sdk/docs/install), and a Google Cloud project where you may use BigQuery and Vertex AI
- The toolbox and the agents run on your computer. BigQuery reads a few kilobytes. The Gemini calls cost a little, so look at the price list of your project first

## 1. Get the code and install

```bash
git clone https://github.com/HIMANSHU17GAUR/google-adk-course
cd google-adk-course/hands_on/shared-toolbox
python3 -m venv .venv
source .venv/bin/activate
pip install -r toolbox_server/requirements.txt -r agents/incident_agent/requirements.txt
```

## 2. Two logins, one project

```bash
gcloud auth login
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
gcloud services enable bigquery.googleapis.com aiplatform.googleapis.com
```

## 3. Prepare the data

```bash
bq query --use_legacy_sql=false < data/setup.sql
```

Check it in the Console, BigQuery, dataset `it_ops`:

```sql
SELECT service, COUNT(*) AS errors FROM it_ops.logs WHERE severity = 'ERROR' GROUP BY service
```

You should see `payments-api` 40 and `web-shop` 13.

The tool looks only at the last 60 minutes. If the agents find no errors later, run `setup.sql` again.

## 4. See why a copy is dangerous

```bash
cd why_not_copy
python ask_both.py
cd ..
```

Team one sees 40 errors. Team two sees an empty list, and no error message.

## 5. Start the toolbox (terminal 1)

```bash
export GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
cd toolbox_server
python server.py
```

You should see `Uvicorn running on http://127.0.0.1:8080`. Leave this terminal open.

## 6. Test it without an agent (terminal 2)

```bash
npx @modelcontextprotocol/inspector
```

Open the full address that it prints. Then: **Add servers**, **Add manually**, type **Streamable HTTP**, address `http://127.0.0.1:8080/mcp`, and connect. Open **Tools**, choose `find_errors`, and write `payments-api`. You should see 40.

## 7. Start the two agents (terminal 3)

```bash
source .venv/bin/activate
cp agents/incident_agent/.env.example agents/incident_agent/.env
cp agents/support_agent/.env.example agents/support_agent/.env
```

Write your project ID into both `.env` files. Then:

```bash
adk web --port 8000 agents
```

Open http://127.0.0.1:8000, choose an agent on the top, and ask:

| Agent | Question |
|---|---|
| `incident_agent` | Customers cannot pay in the web shop. What is going on? |
| `incident_agent` | Does the service payments have errors now? |
| `support_agent` | A customer writes: I cannot pay in your web shop. What can I answer? |

A model does not always use the same words. The facts must be the same: version v2.4.1, too many connections, 40 errors.

## 8. One word changes

```bash
bq query --use_legacy_sql=false < data/new_word.sql
```

Ask both agents again. They see no errors now, because the tool looks for the old word.

Repair one line. Stop the toolbox with Ctrl + C, then in terminal 1:

```bash
diff server.py server_repaired.py
cp server_repaired.py server.py
python server.py
```

Ask both agents again. You do not need to change or restart them.

## If something does not work

| You see | Do this |
|---|---|
| `address already in use` | An old server is still open. Stop it with Ctrl + C |
| `Not Found`, 404 | Write `/mcp` at the end of the address |
| `Failed to create MCP session` in the terminal, and the agent uses no tools | Start the toolbox first, then ask the agent |
| The tools show no errors | Run `data/setup.sql` again. The data is too old |
| `Could not find default credentials` | Do the second login of step 2 |
| `403` from the model | Check the project in the `.env` file, and if Vertex AI is switched on |
| `Project was not passed` | Set `GOOGLE_CLOUD_PROJECT` in the terminal of the toolbox |

## Good to know

- `tool_filter` only hides a tool from an agent. It is not a lock. This toolbox has no login, so keep it on your own computer (`127.0.0.1`). The lock comes in session 3, when we go to the cloud.
- The shop, the services and the numbers are examples. They are not from a real company.

## Homework

Write a fourth tool, `open_incidents`, in `server.py`. The table `it_ops.incidents` already exists. Restart the toolbox, and ask the incident agent: do we have open incidents?

## Clean up

```bash
bq rm -r -f it_ops
```

Connect with me on LinkedIn: https://www.linkedin.com/in/higa17
