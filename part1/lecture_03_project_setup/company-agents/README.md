# Company agents

The agents of Blue Basket, our practice shop.

## Start in five minutes

1. Install uv and the Google Cloud CLI.
2. `git clone` this project, and open the folder.
3. `uv sync`
4. `cp .env.example .env`, then write your project into the copy.
5. `gcloud auth application-default login`
6. `uv run adk web agents`

## Rules

- Never commit a key or the file `.env`.
- New package? `uv add`, and commit `uv.lock` too.
- Every agent has its own folder in `agents`.
- Questions? Ask in the channel of the agent team.
