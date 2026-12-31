# Blue Basket: from the laptop to production

The project of Lecture 21 (Google ADK course, Part 1). Four small agents behind one door, called
the company desk. We put them into a box, run three copies, pull the plug, count the money, and
go through a launch list. **The shop and the people are invented.**

Nothing in this project deploys by itself. For the cloud commands, there is a small imitation of
gcloud in the folder `look/`. It only reads the command out.

## Start on your laptop

    cp .env.example .env          # put in your project, or a key from AI Studio
    uv sync
    uv run --env-file .env uvicorn server.app:app --port 8080

In a second window:

    uv run python -m scripts.ask http://localhost:8080 chat-1 "How is the payments service?"
    uv run python -m scripts.ask http://localhost:8080 chat-2 "Is invoice R-78 correct?"          # Omar may not
    uv run python -m scripts.ask http://localhost:8080 chat-3 "Is invoice R-78 correct?" grace    # Grace may

`LOGIN=test` is only for a laptop. On Cloud Run, the server refuses to start with it.

## The box (you need Docker)

    docker build -t company-desk:1 .
    docker run -d --name desk --env-file box.env -p 8080:8080 company-desk:1

`box.env` uses a practice model. It needs no login, and it costs nothing.

## Three copies, and one door

    sh scripts/copies.sh own         # each copy has its own file
    sh scripts/copies.sh shared      # one Postgres for all
    uv run python -m scripts.door 8080 8081 8082 8083
    uv run python -m scripts.crowd http://localhost:8080 30
    docker kill ben                  # a crash, while the 30 are waiting
    docker stop ben                  # a goodbye
    sh scripts/copies.sh stop        # clean up

## Look at a cloud command, without running it

    PATH="$PWD/look:$PATH" uv run adk deploy cloud_run --project=my-adk-project --region=europe-west1 agents/company_desk
    PATH="$PWD/look:$PATH" sh cloud/deploy.sh 1.0.0
    PATH="$PWD/look:$PATH" sh cloud/release.sh 10

Without `PATH=...` at the beginning, the real gcloud starts. Then it builds, and it costs money.
`cloud/gke.yaml` was only read in the film, and never run.

## Before the start

    uv run --env-file .env pytest -q
    uv run python -m scripts.roles               # a letter to your administrator
    uv run python -m scripts.bill 500 1          # what does a month cost?
    uv run --env-file .env python -m scripts.fifty     # fifty questions to the real model
    uv run python -m scripts.launch              # may we start?

## An agent that starts without you

    uv run --env-file .env python -m scripts.events
    uv run python -m scripts.ring "How is the payments service?"
    WORD=wrong uv run python -m scripts.ring "How is the payments service?"

## The folders

| Folder | What is inside |
| --- | --- |
| `agents/company_desk` | the door and the four helpers |
| `common` | the tools with the invented data, the daily limit, the practice model |
| `server` | settings, login, and the server |
| `cloud` | build, deploy, release, and the file for GKE |
| `look` | the gcloud that only reads out |
| `scripts` | everything that you start by hand |
| `questions` | the fifty questions |
