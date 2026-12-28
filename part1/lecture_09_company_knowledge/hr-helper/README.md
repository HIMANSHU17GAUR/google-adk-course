# HR helper

An agent that answers questions about the rules of a small bakery. It uses ready made tools, and a small library made from the handbook. Everything is invented: the bakery, the people, the rules, the salaries.

## Start

Install [uv](https://docs.astral.sh/uv/) first.

```bash
uv sync
cp .env.example .env
uv run python -m library.build
uv run python -m scripts.ask_handbook
```

Write your key from AI Studio, or your own Google Cloud project, into the file `.env` before you start. Never put this file on GitHub.

`library.build` turns the handbook into numbers and writes them into one file. Run it again each time you change a page.

## Which file shows what?

| File | What you learn |
|---|---|
| `scripts/helper.py` | asks an agent, and collects calls, answers, tokens and time |
| `scripts/fresh.py`, `scripts/web_search.py` | from memory, or with Google Search, and which page each sentence comes from |
| `scripts/mix_tools.py` | Google Search next to your own tool: an error, and three ways that work |
| `scripts/maps.py`, `scripts/web_page.py` | places near you, and one web page |
| `scripts/sales.py`, `scripts/sales_walls.py` | questions about tables in BigQuery, and three walls around them |
| `scripts/all_in.py` | the whole handbook in the instruction, when is that a good idea? |
| `library/split.py`, `scripts/cut.py` | how to cut documents |
| `library/build.py`, `scripts/meaning.py` | texts become numbers |
| `library/search.py`, `scripts/words.py`, `scripts/why.py` | search by words, search by meaning, and why a section was not found |
| `scripts/signs.py` | find a picture with a sentence |
| `scripts/ask_handbook.py`, `scripts/follow_up.py` | answers with a source, and half questions in a conversation |
| `scripts/not_there.py` | what to say when the answer is not in the handbook |
| `scripts/old_rule.py`, `scripts/who_reads.py` | old rules and secret pages, checked by the code |
| `library/read_pdf.py`, `scripts/new_page.py` | a new page arrives as a PDF |
| `scripts/how_many.py`, `scripts/check_answer.py` | how many sections, and a second look at an answer |
| `scripts/files_tool.py` | the ready made file search of ADK |
| `agents/hr_helper/`, `scripts/morning.py`, `scripts/exam.py` | the finished helper, one morning, and its exam |

## Tests

```bash
uv run pytest -q
```

They need no model and no internet, but the file `.env` must be there. One of them gets red when the library is older than the handbook.

## Good to know

- Most scripts work with a key from AI Studio. `scripts/maps.py`, `scripts/sales.py`, `scripts/sales_walls.py` and `scripts/check_answer.py` need a Google Cloud project and `gcloud auth application-default login`. They only read public tables.
- With a free key from AI Studio, Google Search is not available for the newer models. Turn on billing for the key, or take `google_search` out of the list of tools in `agents/hr_helper/agent.py`.
- Google Search and Google Maps cost money after the free part. Look at the [prices](https://ai.google.dev/gemini-api/docs/pricing) before you ask many questions.
- `library/read_pdf.py` and `library/build.py` send your text to Gemini. Do not use them with private documents before you have read the rules for your key.

This is lesson code. Read it, change it, and test it before you use it for real people.
