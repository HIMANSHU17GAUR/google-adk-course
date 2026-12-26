"""Ask several Gemini models the same questions, and compare the answer, the time and the price.

Before you start (Google Cloud):
    pip install google-genai
    gcloud auth application-default login
    export GOOGLE_CLOUD_PROJECT=my-adk-project
Or with a key from AI Studio:
    export GEMINI_API_KEY=your-key
Run:
    python model_test.py
This program calls paid models. One complete run costs less than one dollar.
"""
import os
import statistics
import time

from google import genai
from google.genai import types

# Dollars for one million tokens: input, output. Check them on https://aistudio.google.com/docs/pricing
PRICES = {
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-3.8-flash": (0.75, 3.75),       # from 1 January 2027: 1.50 and 7.50
    "gemini-helium": (1.50, 7.50),
    "gemini-4-hydrogen": (1.50, 7.50),
    "gemini-4-neon": (3.00, 15.00),
    "gemini-4-carbon": (4.00, 20.00),
}

# Put your own questions here, with a word or number that a correct answer must contain.
QUESTIONS = {
    "easy": ("A customer writes: 'My parcel says delivered since yesterday, but nothing is here.' "
             "Choose one team: DELIVERY, PAYMENT or RETURNS. Answer with one word.", "DELIVERY"),
    "medium": ("""You help an engineer on call. Data of the last 30 minutes:
payments: error rate 7.4 %, new version started 18 minutes ago, CPU 41 %.
orders: error rate 0.9 %, no new version, it calls payments.
database: connections 98 of 100 in use, normally 35. Errors began 17 minutes ago.
login: error rate 0.1 %.
What is the most likely cause, and what should the engineer do first? Answer in at most 80 words.""", "roll"),
    "difficult": ("""Check this invoice. Contract rules: 1) price per box 24.50. 2) from 100 boxes on, 8 % discount on all boxes.
3) delivery 45.00 per started pallet, one pallet holds 40 boxes. 4) if the goods value after discount is above 5000.00, delivery is free.
5) tax 19 % on goods and delivery. 6) if paid within 10 days, 2 % off the final total including tax.
Invoice: 223 boxes, discount 8 %, delivery 270.00, tax 19 %, paid after 9 days, total 6176.38.
What is the correct amount to pay, and by how much is the invoice wrong? End with a line: CORRECT=<amount> DIFFERENCE=<amount>""", "5861.81"),
}
RUNS = 3
LEVEL = None  # None = the normal thinking level of the model, or "LOW", "MEDIUM", "HIGH"


def make_client():
    if os.environ.get("GEMINI_API_KEY"):
        return genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    return genai.Client(vertexai=True, project=os.environ["GOOGLE_CLOUD_PROJECT"], location="global")


def ask(client, model, question):
    """One question. Returns text, seconds, thinking tokens and price in dollars."""
    config = None
    if LEVEL:
        config = types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_level=LEVEL))
    start = time.time()
    answer = client.models.generate_content(model=model, contents=question, config=config)
    seconds = time.time() - start
    usage = answer.usage_metadata
    thinking = usage.thoughts_token_count or 0
    written = usage.candidates_token_count or 0
    price_in, price_out = PRICES[model]
    dollars = (usage.prompt_token_count * price_in + (thinking + written) * price_out) / 1_000_000
    return answer.text or "", seconds, thinking, dollars


def main():
    client = make_client()
    print(f"{'model':24}{'question':12}{'correct':10}{'seconds':>8}{'thinking':>10}{'$ for 1,000':>13}")
    for model in PRICES:
        for name, (question, expected) in QUESTIONS.items():
            results = []
            for _ in range(RUNS):
                try:
                    results.append(ask(client, model, question))
                except Exception as error:  # for example 404 (region), 429 (too many requests)
                    print(f"{model:24}{name:12}{type(error).__name__}: {str(error)[:80]}")
            if not results:
                continue
            good = sum(expected.lower() in text.replace(",", "").lower() for text, *_ in results)
            middle = [statistics.median(r[i] for r in results) for i in (1, 2, 3)]
            print(f"{model:24}{name:12}{f'{good} of {len(results)}':10}{middle[0]:8.1f}{middle[1]:10.0f}{middle[2] * 1000:13.2f}")


if __name__ == "__main__":
    main()
