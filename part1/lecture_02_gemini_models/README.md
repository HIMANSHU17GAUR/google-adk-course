# Lecture 2: all Gemini models

Video: [All Gemini models: Gemini 3 and Gemini 4, one by one](https://youtu.be/xQ9Rs-Qh1Cs)

This lecture is theory. There is no agent to build.

| File | What it is |
|---|---|
| `Lecture_02_Gemini_models_tables.pdf` | all tables of the lecture: models, prices, tokens, cache, dates, limits, links |
| `token_count.py` | counts the tokens of your own texts, and calculates the price |
| `model_test.py` | asks six models the same three questions, and compares answer, time and price |

## Prepare

```bash
pip install google-genai
gcloud auth application-default login
export GOOGLE_GENAI_USE_VERTEXAI=TRUE
export GOOGLE_CLOUD_PROJECT=my-adk-project
export GOOGLE_CLOUD_LOCATION=global
```

With a key from AI Studio, use this line instead of the four Google Cloud lines:

```bash
export GEMINI_API_KEY=your-key
```

## Count tokens

```bash
python token_count.py
python token_count.py mail.txt orders.json
```

Counting is free of charge. It works well for text. For pictures, PDF files, sound and video it is only an estimate, so look at `usage_metadata` after a real request.

## Compare models

```bash
python model_test.py
```

This program calls paid models. Put your own questions into `QUESTIONS`, that is the best test for your own work.

All facts are from the official Google pages of 25 and 26 December 2026. Prices and names change often, so open the official page before you decide something.
