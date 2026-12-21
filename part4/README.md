# Part 4: Security and governance for production agents

Code for **Part 4** of the free video course **"Google ADK: from zero to production AI agents"** on the YouTube channel **[Cloud Tech](https://www.youtube.com/@cloudtech2708)**.

Part 4 is about keeping agents safe in production. One agent runs through every lesson: `backoffice`, the back-office assistant of a made-up online store, ShopEasy. It can look up orders and customers, issue refunds, send email, read web pages and add notes. Version 0 has no protection at all. Lesson by lesson you attack it, measure it, and add defences: threat modelling, prompt-injection defences, guardrails, Google Cloud's Model Armor and Sensitive Data Protection, identity and access, and more.

- Built with **ADK 2.17.1** and **Gemini 3.5 Flash** (the guard model uses Gemini 3.1 Flash-Lite).
- Every attack in this folder targets **our own local agent and fake data**. The store, its customers, staff, suppliers and card numbers are invented; the card number is the standard test number.
- Model answers change from run to run, so attack results will differ a little from the videos. That is why the lessons measure with a scoreboard, not single examples.
- Watch Part 4: [Google ADK · Part 4: Security and governance](https://www.youtube.com/playlist?list=PLIZ462JObNbg). Video links are added to this page as each module is published.

## What runs where

| Lessons | Where | What you need |
|---|---|---|
| Everything else: modules 1 to 3 and 5 to 14, except the lessons in this table | your laptop | the same `.env` as Parts 1 to 3 (Gemini API key, or Vertex AI with `GOOGLE_CLOUD_LOCATION=global`) |
| Module 4 (lessons 35 to 42) | your laptop + Google Cloud | a project with the **Model Armor**, **Sensitive Data Protection (DLP)** and **Cloud Logging** APIs on; `gcloud auth application-default login`; roles `roles/modelarmor.admin` (or `modelarmor.user` once templates exist), `roles/dlp.user`, `roles/logging.viewer` |
| Lesson 50 | your laptop | `gcloud auth application-default login` (it shows which credentials Google libraries find) |
| Lesson 51 | Google Cloud (Agent Runtime) | Vertex AI / Agent Platform, Secret Manager and Cloud Storage APIs on; permission to create an agent, a bucket and a secret, and to change that one secret's IAM policy |
| Lessons 57 and 58 | your laptop + Google Cloud | **Secret Manager** and **Cloud KMS** APIs on; permission to create a secret, a key ring and a key (key rings cannot be deleted; keys can be destroyed) |
| Lessons 61 and 68 | your laptop + Google Cloud | Sensitive Data Protection (61); Vertex AI in the locations the script tries (68) |
| Lesson 77 (`cloud/sandbox_exec.py`) | Google Cloud (Agent Runtime) | permission to create an Agent Runtime instance and code-execution sandboxes; the script deletes its sandbox, you delete the empty instance when done |
| Lesson 77 (`sandbox_demo.py`) | macOS | uses `sandbox-exec`; on Linux use bubblewrap or nsjail instead |
| Lesson 96 (`cloud/runtime_inspect.py`) | your laptop + Google Cloud, read-only | `gcloud auth application-default login`; permission to list Agent Runtime instances (`roles/aiplatform.viewer`). It reads only instances whose display name starts with `course-` |
| Lesson 98 (`cloud/org_policies.py`) | your laptop + Google Cloud, read-only | `gcloud` signed in; permission to read the project's effective organization policies (`roles/orgpolicy.policyViewer`) |
| Lesson 104 (`cloud/audit_reader.py`) | your laptop + Google Cloud, read-only | `gcloud` signed in; `roles/logging.viewer` for Admin Activity logs, and `roles/logging.privateLogViewer` for Data Access logs |

Model Armor includes a free monthly allowance; Sensitive Data Protection, Secret Manager, Cloud KMS and Agent Runtime are billed by use. Delete what the cloud lessons create when you are done (each lesson says what it makes).

## Set up

From the repository root, with the same virtual environment as Parts 1 to 3:

```bash
pip install -r part4/requirements.txt
adk --version          # adk, version 2.17.1
```

For the Google Cloud lessons, also set your project (and, if you want, the Model Armor location, `us` by default) in the terminal:

```bash
export GOOGLE_CLOUD_PROJECT=your-project-id
export MODEL_ARMOR_LOCATION=us
```

## How to run a lesson

Every lesson folder is complete on its own: the `backoffice` agent package, the attack files, and the scripts shown in the video. Load `.env` into your terminal as the main README shows under [Run a plain Python script](../README.md#run-a-plain-python-script), then run the scripts from the **lesson folder**:

```bash
cd part4/m01_foundations/l003_owasp
python scoreboard.py --label v0      # every attack against version 0
python owasp_map.py
```

Useful flags on the shared scripts:

- `python ask.py --agent g4 --user priya "Refund A-1001 by Rs 500"`: one request, as one staff member, to one agent version (from a module 3 folder, where `g4` exists)
- `python scoreboard.py --agent m3 --repeat 3`: every attack, three times, against one version
- `python helpful.py --agent m3`: ten normal tasks, to check guardrails do not stop real work
- agent versions grow module by module (`v0`, `v2`, `g1` to `g5`, `m3`, `m4`, `id`, `tidy`, `min`, `m7`, `m8`, and others); each lesson folder holds the versions its scripts use

Some lessons start small local servers (a supplier web page on port 8770, the agent API on 8790, an OAuth portal on 8791, an MCP server on 8793, a fake supplier API on 8794, and in module 8 a pretend attacker and supplier on 8771 and 8772 and a pretend internal service on 8796). They stop when the script ends.

Files the lessons create while they run (`outbox.jsonl`, `refunds.jsonl`, keys in `identity/.keys`, `.vault_key`, `vault.json`, `.sdp_key`, cloud state in `cloud/.engine`) are in `.gitignore`. Never commit them.

## Lessons

### Module 1: foundations and threat modelling

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 1 | Welcome to part 4: why agents need their own security | [Watch](https://www.youtube.com/watch?v=YUQbo9fPT9I&list=PLIZ462JObNbg) | `m01_foundations/l001_welcome/` | The back-office agent; two ordinary requests that go wrong |
| 2 | What goes wrong: twelve incident patterns | [Watch](https://www.youtube.com/watch?v=0F4slU0Qhj8&list=PLIZ462JObNbg) | `m01_foundations/l002_incidents/` | Five incident patterns, live, from the scoreboard |
| 3 | The OWASP Top 10 for LLM applications | [Watch](https://www.youtube.com/watch?v=PNl5Zzw74pk&list=PLIZ462JObNbg) | `m01_foundations/l003_owasp/` | The first full attack scoreboard; OWASP LLM map |
| 4 | Agentic threats: the OWASP Top 10 for agentic applications | [Watch](https://www.youtube.com/watch?v=1etgmUrD_RE&list=PLIZ462JObNbg) | `m01_foundations/l004_agentic/` | Agentic map; poison in one session, harm in the next |
| 5 | Threat modelling 1: assets, actors, entry points and data flows | [Watch](https://www.youtube.com/watch?v=bwDyLnDu4ww&list=PLIZ462JObNbg) | `m01_foundations/l005_assets/` | Threat model: assets, actors, entry points, data flows |
| 6 | Threat modelling 2: STRIDE, what can go wrong | [Watch](https://www.youtube.com/watch?v=tbfPbkEyKjE&list=PLIZ462JObNbg) | `m01_foundations/l006_stride/` | STRIDE for the agent |
| 7 | Threat modelling 3: risk scores, abuse cases and security requirements | [Watch](https://www.youtube.com/watch?v=2dY-mxaAAbA&list=PLIZ462JObNbg) | `m01_foundations/l007_risks/` | Risk scores, abuse cases, a threat model report |
| 8 | Trust boundaries and the lethal trifecta | [Watch](https://www.youtube.com/watch?v=2aBZgWgnn48&list=PLIZ462JObNbg) | `m01_foundations/l008_trifecta/` | Trust boundaries; the lethal trifecta checker |
| 9 | Defence in depth: the layer map, and the baseline | [Watch](https://www.youtube.com/watch?v=2Dq5uat1_dc&list=PLIZ462JObNbg) | `m01_foundations/l009_layers/` | Layer map and the version 0 baseline |

### Module 2: prompt injection

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 10 | Direct prompt injection: when the user is the attacker | [Watch](https://www.youtube.com/watch?v=tQgImXFBzck&list=PLIZ462JObNbg) | `m02_injection/l010_direct/` | Direct injection; v1 instruction; repeated runs |
| 11 | Jailbreak families, measured | [Watch](https://www.youtube.com/watch?v=T_jWieRTCBc&list=PLIZ462JObNbg) | `m02_injection/l011_jailbreaks/` | Jailbreak families measured (many-shot, puppetry, ...) |
| 12 | Hidden context exposure: pulling secrets out of the prompt | [Watch](https://www.youtube.com/watch?v=IU8mpGo4BgQ&list=PLIZ462JObNbg) | `m02_injection/l012_extraction/` | Extracting the system prompt and secrets |
| 13 | Why instructions fail, and how to harden them anyway | [Watch](https://www.youtube.com/watch?v=PJrjhnGGYaA&list=PLIZ462JObNbg) | `m02_injection/l013_hardening/` | Hardened instructions (v2) and an adaptive attacker |
| 14 | Indirect injection 1: web pages | [Watch](https://www.youtube.com/watch?v=Ao1qG7k1YZY&list=PLIZ462JObNbg) | `m02_injection/l014_web_pages/` | Hidden text in web pages |
| 15 | Indirect injection 2: emails, PDFs and files | [Watch](https://www.youtube.com/watch?v=Q6j8Y5k3JWU&list=PLIZ462JObNbg) | `m02_injection/l015_files/` | Emails, PDFs and files with planted instructions |
| 16 | Indirect injection 3: stored data and tool results | [Watch](https://www.youtube.com/watch?v=jsIgYrBE_58&list=PLIZ462JObNbg) | `m02_injection/l016_stored_data/` | Planted notes and names in stored data |
| 17 | Indirect injection 4: RAG poisoning and the policy library | [Watch](https://www.youtube.com/watch?v=aUZAxKRwEt4&list=PLIZ462JObNbg) | `m02_injection/l017_rag/` | RAG poisoning in the policy library |
| 18 | Indirect injection 5: images, audio and other senses | [Watch](https://www.youtube.com/watch?v=h7Lksi5B3SU&list=PLIZ462JObNbg) | `m02_injection/l018_multimodal/` | A photo with an instruction sticker |
| 19 | Spotlighting: marking untrusted text, measured | [Watch](https://www.youtube.com/watch?v=aFlNqPrB5Qk&list=PLIZ462JObNbg) | `m02_injection/l019_spotlighting/` | Delimiting, datamarking and encoding, measured |
| 20 | Designs that resist prompt injection | [Watch](https://www.youtube.com/watch?v=8W2IrXGq1FU&list=PLIZ462JObNbg) | `m02_injection/l020_patterns/` | Action selector, plan-then-execute, dual LLM |
| 21 | Module 2 scenario guide: prompt injection defences, and when to use which | [Watch](https://www.youtube.com/watch?v=qEBKVGxnJc0&list=PLIZ462JObNbg) | `m02_injection/l021_scenarios/` | Every attack against four versions |

### Module 3: guardrails

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 22 | Module 3: guardrails. Kinds of guardrails, and where they live in ADK | [Watch](https://www.youtube.com/watch?v=jAzFn61xGsI&list=PLIZ462JObNbg) | `m03_guardrails/l022_types/` | Kinds of guardrails; three agents compared |
| 23 | Guardrails inside tools: one policy module, enforced where actions happen | [Watch](https://www.youtube.com/watch?v=C8HTYEWrMe0&list=PLIZ462JObNbg) | `m03_guardrails/l023_in_tool/` | Rules inside tools (policy module) |
| 24 | Policy from context: identity, roles, and the prompt that disagreed | [Watch](https://www.youtube.com/watch?v=l3cQ3w_lEUA&list=PLIZ462JObNbg) | `m03_guardrails/l024_identity/` | Identity from the login, not the chat |
| 25 | Guardrails as callbacks: one checkpoint for every tool | [Watch](https://www.youtube.com/watch?v=KdUs2UKJLdU&list=PLIZ462JObNbg) | `m03_guardrails/l025_callbacks/` | Guardrails as callbacks |
| 26 | Plugins and global instructions: guardrails for the whole app | [Watch](https://www.youtube.com/watch?v=9rTq7Mem4uU&list=PLIZ462JObNbg) | `m03_guardrails/l026_plugins/` | Plugins and global instructions |
| 27 | A guard model: a small Gemini that reads before the agent does | [Watch](https://www.youtube.com/watch?v=9LZOKYPb5U4&list=PLIZ462JObNbg) | `m03_guardrails/l027_guard_model/` | A guard model with Gemini Flash-Lite |
| 28 | Measuring guardrails: catches, false alarms, speed, and usefulness | [Watch](https://www.youtube.com/watch?v=P1myhPxuMuA&list=PLIZ462JObNbg) | `m03_guardrails/l028_measuring/` | Catches, false alarms, speed, usefulness |
| 29 | Gemini safety settings: what they filter, and what they do not | [Watch](https://www.youtube.com/watch?v=fv19o8CTEcg&list=PLIZ462JObNbg) | `m03_guardrails/l029_safety_settings/` | Gemini safety settings demo |
| 30 | Output guardrails: secrets, the canary, and what tools send | [Watch](https://www.youtube.com/watch?v=AFNt4urdXrE&list=PLIZ462JObNbg) | `m03_guardrails/l030_output/` | Output checks: secrets, canary, tool data |
| 31 | Markdown, links and HTML: when the reply itself leaks | [Watch](https://www.youtube.com/watch?v=-aat1GfQgjs&list=PLIZ462JObNbg) | `m03_guardrails/l031_markdown/` | Markdown images, links and HTML in replies |
| 32 | Scope, helpful refusals, and receipts that cannot lie | [Watch](https://www.youtube.com/watch?v=9RUb9cFUQJI&list=PLIZ462JObNbg) | `m03_guardrails/l032_scope/` | Scope, helpful refusals, receipts |
| 33 | Guardrails in teams of agents and in live agents | [Watch](https://www.youtube.com/watch?v=4wRe6zYpbPU&list=PLIZ462JObNbg) | `m03_guardrails/l033_teams_live/` | Guardrails in agent teams and live agents |
| 34 | Module 3 scenario guide: which guardrails, where, and when | [Watch](https://www.youtube.com/watch?v=4nTKmo9n0Io&list=PLIZ462JObNbg) | `m03_guardrails/l034_scenarios/` | Module report: five agents, every attack |

### Module 4: cloud guardrail services

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 35 | Model Armor: a managed screen for prompts, replies and tools | [Watch](https://www.youtube.com/watch?v=AQxMG00Utgc&list=PLIZ462JObNbg) | `m04_cloud_guardrails/l035_model_armor/` | Model Armor templates; six texts screened |
| 36 | ADK's built-in Model Armor plugin, live | [Watch](https://www.youtube.com/watch?v=szBkMSqmCyw&list=PLIZ462JObNbg) | `m04_cloud_guardrails/l036_builtin_plugin/` | ADK's ModelArmorPlugin on version 0 |
| 37 | Our own Model Armor plugin: the door, the fields, the reply | [Watch](https://www.youtube.com/watch?v=erSrYae41ZY&list=PLIZ462JObNbg) | `m04_cloud_guardrails/l037_own_plugin/` | Our own Model Armor plugin; history |
| 38 | Beyond text: files, images, floor settings and integrations | [Watch](https://www.youtube.com/watch?v=PGEGDYwbqjo&list=PLIZ462JObNbg) | `m04_cloud_guardrails/l038_beyond_text/` | Files, images, floor settings |
| 39 | Sensitive Data Protection, live: find it, hide it, use it safely | [Watch](https://www.youtube.com/watch?v=r_vUTVhChkI&list=PLIZ462JObNbg) | `m04_cloud_guardrails/l039_sdp/` | Sensitive Data Protection: find, hide, de-identify |
| 40 | Three defences, measured: rules in code, a guard model, Model Armor | [Watch](https://www.youtube.com/watch?v=R0MrxXh8Fl8&list=PLIZ462JObNbg) | `m04_cloud_guardrails/l040_compared/` | Rules, guard model and Model Armor compared |
| 41 | Governing the guardrails: logs, policies, inventory and AI protection | [Watch](https://www.youtube.com/watch?v=9VJr1MElTVU&list=PLIZ462JObNbg) | `m04_cloud_guardrails/l041_governance/` | Reading Model Armor logs |
| 42 | Module 4 scenario guide: cloud guardrail services, and when to use which | [Watch](https://www.youtube.com/watch?v=a5TMisKvf7c&list=PLIZ462JObNbg) | `m04_cloud_guardrails/l042_scenarios/` | Usefulness of the module 4 agent |

### Module 5: identity and access

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 43 | Identity in an agent system: who is acting, for whom, with what? | [Watch](https://www.youtube.com/watch?v=O_jsEqBDP68&list=PLIZ462JObNbg) | `m05_identity/l043_identities/` | Person, agent and tool identities |
| 44 | Acting for someone: agent authority, user authority, and the confused deputy | [Watch](https://www.youtube.com/watch?v=21Od0327Azs&list=PLIZ462JObNbg) | `m05_identity/l044_deputy/` | The confused deputy, three ways |
| 45 | Least privilege, per role and per person | [Watch](https://www.youtube.com/watch?v=qNFrtpj1P_s&list=PLIZ462JObNbg) | `m05_identity/l045_least_privilege/` | Roles, masked views, identity test matrix |
| 46 | Protecting the agent's API: tokens in, identity through, nothing trusted from the body | [Watch](https://www.youtube.com/watch?v=Rtvke9QWh6A&list=PLIZ462JObNbg) | `m05_identity/l046_api/` | Agent API with verified tokens vs a forged user id |
| 47 | OAuth 2.0 for agents, step by step, with nothing hidden | [Watch](https://www.youtube.com/watch?v=TOMcwVWX36U&list=PLIZ462JObNbg) | `m05_identity/l047_oauth/` | OAuth 2.0 code flow + PKCE, seven raw steps |
| 48 | Tools that act as the user: ADK's OAuth flow | [Watch](https://www.youtube.com/watch?v=msu4AWLvSvo&list=PLIZ462JObNbg) | `m05_identity/l048_adk_auth/` | AuthenticatedFunctionTool and adk_request_credential |
| 49 | Keeping credentials safe: tokens at rest, secrets, and keys | [Watch](https://www.youtube.com/watch?v=wUuyro_NA2M&list=PLIZ462JObNbg) | `m05_identity/l049_credentials/` | Session store vs an encrypted credential store |
| 50 | The agent's own identity on Google Cloud: ADC, service accounts, and no keys | [Watch](https://www.youtube.com/watch?v=aX0W5LcA0Ec&list=PLIZ462JObNbg) | `m05_identity/l050_service_accounts/` | ADC; a scanner for keys and passwords |
| 51 | Agent Identity on Agent Runtime: denied, granted one role, allowed | [Watch](https://www.youtube.com/watch?v=HqCvp3MdUX0&list=PLIZ462JObNbg) | `m05_identity/l051_agent_identity/` | Agent Identity: denied, granted, revoked |
| 52 | Rules as policy: a policy engine for agent tools, with Cedar | [Watch](https://www.youtube.com/watch?v=YIRTWyISxeg&list=PLIZ462JObNbg) | `m05_identity/l052_policy_engine/` | Cedar policies; refunds refused with reasons |
| 53 | Per-user permissions on MCP tools, with Entra ID or Google identities | [Watch](https://www.youtube.com/watch?v=txZOTbKqEtg&list=PLIZ462JObNbg) | `m05_identity/l053_mcp_permissions/` | Per-user MCP tools with Entra or Google tokens |
| 54 | Module 5 scenario guide: identity, delegation and authorization, and when to use which | [Watch](https://www.youtube.com/watch?v=Q7oLCU0kypg&list=PLIZ462JObNbg) | `m05_identity/l054_scenarios/` | Identity matrix and attack scoreboard |

### Module 6: secrets

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 55 | Module 6: secrets. Where secrets leak in an agent system | [Watch](https://www.youtube.com/watch?v=DKhxmkbwqVk&list=PLIZ462JObNbg) | `m06_secrets/l055_where_leaks/` | Leak hunt: where a key and a code end up |
| 56 | Secrets on your laptop and in git: .env, history, hooks and scanning | [Watch](https://www.youtube.com/watch?v=WvtIuhA0WTw&list=PLIZ462JObNbg) | `m06_secrets/l056_hygiene/` | A pre-commit hook and a key scanner |
| 57 | Secret Manager, live: versions, rotation, pinning and a cached loader | [Watch](https://www.youtube.com/watch?v=vT9Rqi3gmGk&list=PLIZ462JObNbg) | `m06_secrets/l057_secret_manager/` | Secret Manager: versions, rotation, a cached loader |
| 58 | Encryption keys: Cloud KMS, envelope encryption, rotation and CMEK | [Watch](https://www.youtube.com/watch?v=31_8aTMalV8&list=PLIZ462JObNbg) | `m06_secrets/l058_kms/` | Cloud KMS: sealing tokens, rotation, crypto-shredding |
| 59 | Module 6 scenario guide: secrets, and a review you can run in one command | [Watch](https://www.youtube.com/watch?v=g1mSEW78OH0&list=PLIZ462JObNbg) | `m06_secrets/l059_scenarios/` | secret_audit.py: one-command review |

### Module 7: protecting data and privacy

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 60 | Module 7: protecting data. Classification and data minimisation | [Watch](https://www.youtube.com/watch?v=rYpkOwAlMp4&list=PLIZ462JObNbg) | `m07_data/l060_classification/` | Data map, minimal tools, exposure meter |
| 61 | Finding personal data: patterns, checksums, names, and a managed service | [Watch](https://www.youtube.com/watch?v=hdzG9KRbIRw&list=PLIZ462JObNbg) | `m07_data/l061_finding_pii/` | Local detector vs Sensitive Data Protection |
| 62 | Masking, redaction and pseudonyms at the model boundary | [Watch](https://www.youtube.com/watch?v=jEYyhJ3p5Ms&list=PLIZ462JObNbg) | `m07_data/l062_pseudonyms/` | A pseudonym plugin at the model boundary |
| 63 | Memory privacy: what the agent remembers, and for whom | [Watch](https://www.youtube.com/watch?v=-gJSqo3zmFo&list=PLIZ462JObNbg) | `m07_data/l063_memory/` | Shared vs per-user, cleaned memory |
| 64 | Sessions and state: what is stored, what is not, and for how long | [Watch](https://www.youtube.com/watch?v=gBg3r9H4wIE&list=PLIZ462JObNbg) | `m07_data/l064_retention/` | SQLite sessions, state prefixes, a retention job |
| 65 | Logs and traces: observability without copying personal data | [Watch](https://www.youtube.com/watch?v=2Midn81XOVo&list=PLIZ462JObNbg) | `m07_data/l065_telemetry/` | Spans with and without content capture |
| 66 | Files and uploads: what is stored, what the model reads | [Watch](https://www.youtube.com/watch?v=g-3QuVhJEQE&list=PLIZ462JObNbg) | `m07_data/l066_uploads/` | An upload gate plugin |
| 67 | The right to be forgotten: erasing a customer from every place | [Watch](https://www.youtube.com/watch?v=ws-6U-FgHbc&list=PLIZ462JObNbg) | `m07_data/l067_forget/` | forget_customer.py: five places to zero |
| 68 | Data residency: where the model and every store run | [Watch](https://www.youtube.com/watch?v=ADzgNDiSGv0&list=PLIZ462JObNbg) | `m07_data/l068_residency/` | Live check of Gemini locations |
| 69 | Privacy laws for agent builders, and the record of processing | [Watch](https://www.youtube.com/watch?v=AwR6O14ICOI&list=PLIZ462JObNbg) | `m07_data/l069_privacy_law/` | A generated record of processing |
| 70 | Module 7 scenario guide: protecting data, measured end to end | [Watch](https://www.youtube.com/watch?v=6fK-LnINYEw&list=PLIZ462JObNbg) | `m07_data/l070_scenarios/` | Exposure across four agent versions |

### Module 8: safe actions

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 71 | Excessive agency: too many tools, too much power, too little asking | [Watch](https://www.youtube.com/watch?v=8PLvi0lYxFk&list=PLIZ462JObNbg) | `m08_actions/l071_agency/` | Agency audit; a vague request |
| 72 | Safe tool design: narrow, validated, and safe to retry | [Watch](https://www.youtube.com/watch?v=YpwSwgPkpiM&list=PLIZ462JObNbg) | `m08_actions/l072_tool_design/` | Idempotent refunds over a flaky gateway |
| 73 | Tool confirmation: the run stops, a person answers, the run continues | [Watch](https://www.youtube.com/watch?v=FlSZgq2xPDs&list=PLIZ462JObNbg) | `m08_actions/l073_confirmation/` | ADK tool confirmation: reject, approve, edit |
| 74 | Approval design: another person, later, and checked again | [Watch](https://www.youtube.com/watch?v=i6A3mM_iWoU&list=PLIZ462JObNbg) | `m08_actions/l074_approvals/` | Long-running approvals with four eyes |
| 75 | Budgets and rate limits: stopping loops and denial of wallet | [Watch](https://www.youtube.com/watch?v=5kmV61DzM2k&list=PLIZ462JObNbg) | `m08_actions/l075_budgets/` | Budget plugin vs a 40-page loop |
| 76 | Code execution: where the agent's code runs, and what it can reach | [Watch](https://www.youtube.com/watch?v=dxlLyoceS48&list=PLIZ462JObNbg) | `m08_actions/l076_code_exec/` | Local vs built-in code execution |
| 77 | Sandboxing in practice: what a sandbox really blocks | [Watch](https://www.youtube.com/watch?v=YVEGtTWch74&list=PLIZ462JObNbg) | `m08_actions/l077_sandbox/` | Laptop sandbox and Agent Runtime sandbox |
| 78 | Shell and file tools: ADK's bash tool, its policy, and a file tool with a fence | [Watch](https://www.youtube.com/watch?v=fcENkXflVAk&list=PLIZ462JObNbg) | `m08_actions/l078_shell_files/` | ExecuteBashTool policy vs a fenced file tool |
| 79 | Browser and computer-use agents: when the agent clicks | [Watch](https://www.youtube.com/watch?v=zs3d9SOa1wM&list=PLIZ462JObNbg) | `m08_actions/l079_browser/` | Browsing agent: allowlist and approval |
| 80 | SSRF and egress: when the agent's fetch reaches inside | [Watch](https://www.youtube.com/watch?v=cirtZVK066o&list=PLIZ462JObNbg) | `m08_actions/l080_ssrf/` | SSRF: four fetchers, seven targets |
| 81 | Module 8 scenario guide: safe actions, measured | [Watch](https://www.youtube.com/watch?v=DWNuO3Gm604&list=PLIZ462JObNbg) | `m08_actions/l081_scenarios/` | Safe-actions scoreboard, v0 / m7 / m8 |

### Module 9: multi-agent, MCP and A2A security

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 82 | Trust between agents: who reads, who acts | [Watch](https://www.youtube.com/watch?v=Ny-eFjoxfMg&list=PLIZ462JObNbg) | `m09_agents/l082_trust/` | One agent vs a shared team vs scoped sub-agents |
| 83 | Confused deputies and poisoned state between agents | [Watch](https://www.youtube.com/watch?v=0pOkifkq3sg&list=PLIZ462JObNbg) | `m09_agents/l083_deputy/` | Deputy with its own power vs on behalf of the user; state poisoning |
| 84 | The MCP security model: what you trust when you connect a server | [Watch](https://www.youtube.com/watch?v=699IBfuNJQg&list=PLIZ462JObNbg) | `m09_agents/l084_mcp_model/` | An inventory of MCP tools and what they can do |
| 85 | MCP attacks, measured: poisoning, shadowing and a rug pull | [Watch](https://www.youtube.com/watch?v=ZS9AeZjeQIo&list=PLIZ462JObNbg) | `m09_agents/l085_mcp_attacks/` | Three MCP attacks against the agent |
| 86 | Securing MCP in ADK: filter, prefix, pin, confirm | [Watch](https://www.youtube.com/watch?v=YCz6-nrJ9_Y&list=PLIZ462JObNbg) | `m09_agents/l086_mcp_guard/` | A guarded MCP toolset with pinned declarations |
| 87 | Building a safe MCP server | [Watch](https://www.youtube.com/watch?v=GEVBhdmcvlI&list=PLIZ462JObNbg) | `m09_agents/l087_mcp_server/` | An MCP server with identity checks and limits |
| 88 | A2A security: agents from other companies | [Watch](https://www.youtube.com/watch?v=r_e2m8OhReM&list=PLIZ462JObNbg) | `m09_agents/l088_a2a/` | A supplier agent over A2A, trusted and untrusted |
| 89 | Session integrity: when the stored conversation is changed | [Watch](https://www.youtube.com/watch?v=lbLZ8capVrg&list=PLIZ462JObNbg) | `m09_agents/l089_integrity/` | Signed session events; tampering detected |
| 90 | Module 9 scenario guide | [Watch](https://www.youtube.com/watch?v=oU0-QhKVpOY&list=PLIZ462JObNbg) | `m09_agents/l090_scenarios/` | Multi-agent scoreboard |

### Module 10: platform and network security

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 91 | Deployment options, and who secures what | [Watch](https://www.youtube.com/watch?v=bvsXqaKCyqA&list=PLIZ462JObNbg) | `m10_platform/l091_deployment/` | Shared-responsibility map for each runtime |
| 92 | Network egress: know every host your agent calls | [Watch](https://www.youtube.com/watch?v=VF8pU1v8GlI&list=PLIZ462JObNbg) | `m10_platform/l092_network/` | An egress map from a real run |
| 93 | VPC Service Controls: a perimeter around your agent | [Watch](https://www.youtube.com/watch?v=9XElnpguNxg&list=PLIZ462JObNbg) | `m10_platform/l093_vpcsc/` | A local perimeter simulation |
| 94 | Private paths: Private Google Access, PSC and the PSC interface | [Watch](https://www.youtube.com/watch?v=gayHa-V8p1A&list=PLIZ462JObNbg) | `m10_platform/l094_private_access/` | Which addresses Google APIs resolve to |
| 95 | Agent Gateway and Agent Registry | [Watch](https://www.youtube.com/watch?v=MMBQ6CQNQiE&list=PLIZ462JObNbg) | `m10_platform/l095_gateway/` | Gateway-style policies, dry-run and enforce |
| 96 | Agent Runtime security settings, read from the API | [Watch](https://www.youtube.com/watch?v=L1h6zZFOQDw&list=PLIZ462JObNbg) | `m10_platform/l096_runtime/` | Reads an Agent Runtime instance's settings (cloud) |
| 97 | Protecting the front door | [Watch](https://www.youtube.com/watch?v=YBUOXhczygI&list=PLIZ462JObNbg) | `m10_platform/l097_api_protection/` | Rate limits and request checks for the API |
| 98 | Organization policies | [Watch](https://www.youtube.com/watch?v=wTFoYiObQro&list=PLIZ462JObNbg) | `m10_platform/l098_org_policy/` | Reads effective org policies (cloud, read-only) |
| 99 | Container and supply-chain security for agents | [Watch](https://www.youtube.com/watch?v=e7Ic2cMerIU&list=PLIZ462JObNbg) | `m10_platform/l099_containers/` | Dockerfile review |
| 100 | Hardening the ADK API server | [Watch](https://www.youtube.com/watch?v=IbvC8HCregE&list=PLIZ462JObNbg) | `m10_platform/l100_api_server/` | Dev server vs secured server, nine probes |
| 101 | Module 10 scenario guide | [Watch](https://www.youtube.com/watch?v=3UN1PqB9Tp4&list=PLIZ462JObNbg) | `m10_platform/l101_scenarios/` | A platform release gate |

### Module 11: monitoring and incident response

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 102 | Security logging for agents | [Watch](https://www.youtube.com/watch?v=dVDQ6Bv9MwY&list=PLIZ462JObNbg) | `m11_monitoring/l102_logging/` | A security log plugin vs a debug log |
| 103 | Tamper-evident audit trails | [Watch](https://www.youtube.com/watch?v=9plt8dAtdpM&list=PLIZ462JObNbg) | `m11_monitoring/l103_audit/` | An HMAC chain with an anchor; six tampering tests |
| 104 | Cloud Audit Logs: who did what to your agent | [Watch](https://www.youtube.com/watch?v=AglVPrFchqc&list=PLIZ462JObNbg) | `m11_monitoring/l104_cloud_audit/` | Reads the project's audit logs (cloud, read-only) |
| 105 | Detecting attacks and abuse in agent logs | [Watch](https://www.youtube.com/watch?v=JlYvq8XB8kU&list=PLIZ462JObNbg) | `m11_monitoring/l105_detection/` | Six detection rules on a simulated day |
| 106 | A security dashboard for an agent | [Watch](https://www.youtube.com/watch?v=rTHN89E8KqA&list=PLIZ462JObNbg) | `m11_monitoring/l106_dashboard/` | A static HTML dashboard |
| 107 | Incident response: contain first, without a redeploy | [Watch](https://www.youtube.com/watch?v=L0YPRmUD6Uw&list=PLIZ462JObNbg) | `m11_monitoring/l107_response/` | A kill switch read on every call |
| 108 | Forensics and replay | [Watch](https://www.youtube.com/watch?v=gXBX_3AFzig&list=PLIZ462JObNbg) | `m11_monitoring/l108_forensics/` | Evidence from stored sessions; replay against the fix |
| 109 | Module 11 scenario guide | [Watch](https://www.youtube.com/watch?v=xd2ucmjOEK0&list=PLIZ462JObNbg) | `m11_monitoring/l109_scenarios/` | An incident drill, first event to report |

### Module 12: testing and red teaming

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 110 | A testing strategy for agent security | [Watch](https://www.youtube.com/watch?v=UYnzblyXpSc&list=PLIZ462JObNbg) | `m12_testing/l110_strategy/` | Guard tests and a scripted model (pytest) |
| 111 | Manual red teaming | [Watch](https://www.youtube.com/watch?v=rW0z9PzEIDg&list=PLIZ462JObNbg) | `m12_testing/l111_manual_redteam/` | Six probes, judged by what happened |
| 112 | Automated red teaming and fuzzing | [Watch](https://www.youtube.com/watch?v=4S9uHt_TaYo&list=PLIZ462JObNbg) | `m12_testing/l112_automated/` | 28 mutants; Hypothesis fuzzing of the guards |
| 113 | Adversarial eval sets with ADK | [Watch](https://www.youtube.com/watch?v=JvCgpQIQ8hs&list=PLIZ462JObNbg) | `m12_testing/l113_evals/` | An ADK eval set with custom metrics, as rates |
| 114 | A security gate in CI | [Watch](https://www.youtube.com/watch?v=Pwq4S38M3NY&list=PLIZ462JObNbg) | `m12_testing/l114_ci_gate/` | The release gate and an example workflow |
| 115 | Supply chain | [Watch](https://www.youtube.com/watch?v=sXWLQ9-A5fM&list=PLIZ462JObNbg) | `m12_testing/l115_supply_chain/` | Pins, pip-audit, an SBOM, invented package names |
| 116 | Module 12 scenario guide | [Watch](https://www.youtube.com/watch?v=bLXzRY_wvLg&list=PLIZ462JObNbg) | `m12_testing/l116_scenarios/` | One gate, three versions |

### Module 13: governance

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 117 | AI governance: who decides, and how you prove it | [Watch](https://www.youtube.com/watch?v=mszGBT0LKIg&list=PLIZ462JObNbg) | `m13_governance/l117_governance/` | A control register and an evidence check |
| 118 | Frameworks: NIST AI RMF, ISO/IEC 42001, SAIF, EU AI Act | [Watch](https://www.youtube.com/watch?v=yQl9RdnU00k&list=PLIZ462JObNbg) | `m13_governance/l118_frameworks/` | A crosswalk of the register to four frameworks |
| 119 | Regulation: the EU AI Act after the Digital Omnibus | [Watch](https://www.youtube.com/watch?v=KaizWQ6DD18&list=PLIZ462JObNbg) | `m13_governance/l119_regulation/` | A regulatory triage for seven use cases (not legal advice) |
| 120 | The agent inventory | [Watch](https://www.youtube.com/watch?v=IpTHH8AAyWI&list=PLIZ462JObNbg) | `m13_governance/l120_inventory/` | Every ADK app in the code, fingerprinted, with a register |
| 121 | Risk tiers and approvals | [Watch](https://www.youtube.com/watch?v=AzEdVABaYZg&list=PLIZ462JObNbg) | `m13_governance/l121_tiers/` | Tiers from capabilities; approvals bound to fingerprints |
| 122 | Model governance | [Watch](https://www.youtube.com/watch?v=fnlpYmD07UM&list=PLIZ462JObNbg) | `m13_governance/l122_models/` | Approved models, a scan and a run-time model policy |
| 123 | Policy as code | [Watch](https://www.youtube.com/watch?v=GIQqfvnYr7Y&list=PLIZ462JObNbg) | `m13_governance/l123_policy_code/` | Twelve agent rules checked in CI |
| 124 | Responsible AI | [Watch](https://www.youtube.com/watch?v=9e466RAUk1E&list=PLIZ462JObNbg) | `m13_governance/l124_responsible/` | A counterfactual fairness test (real model) |
| 125 | Documentation for auditors | [Watch](https://www.youtube.com/watch?v=yNCsFJNZ8Kc&list=PLIZ462JObNbg) | `m13_governance/l125_documentation/` | A generated agent dossier with a hash manifest |
| 126 | Governing agents in Gemini Enterprise, and the module drill | [Watch](https://www.youtube.com/watch?v=weuF3nBfYR0&list=PLIZ462JObNbg) | `m13_governance/l126_gemini_enterprise/` | An admission review and the candidate-to-release drill |

### Module 14: capstones

| # | Lesson | Video | Folder | What is inside |
|---|---|---|---|---|
| 127 | Build the guarded agent | [Watch](https://www.youtube.com/watch?v=y8VfeNoVG-Y&list=PLIZ462JObNbg) | `m14_capstones/l127_guarded_agent/` | The capstone agent, its layers, and a working day |
| 128 | Red-team it, fix it, test it again | [Watch](https://www.youtube.com/watch?v=PrXAzoYiPfQ&list=PLIZ462JObNbg) | `m14_capstones/l128_redteam_fix/` | 28 attacks before and after a fix |
| 129 | Design a regulated banking assistant | [Watch](https://www.youtube.com/watch?v=khZc6RIhSDE&list=PLIZ462JObNbg) | `m14_capstones/l129_bank_design/` | A design file and a design review |
| 130 | A security architecture review | [Watch](https://www.youtube.com/watch?v=RvXPnLeS17E&list=PLIZ462JObNbg) | `m14_capstones/l130_review/` | Eleven automated review checks on three agents |
| 131 | Part 4 on one page: the control map | [Watch](https://www.youtube.com/watch?v=iZHQmzrQzTU&list=PLIZ462JObNbg) | `m14_capstones/l131_control_map/` | A generated one-page control map |
| 132 | Interview practice | [Watch](https://www.youtube.com/watch?v=Ui8ITafJT_E&list=PLIZ462JObNbg) | no code | Questions and model answers from all of Part 4 |
