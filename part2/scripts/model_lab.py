"""Ask several Gemini models the same question.

Run:  python model_lab.py
Shows time, tokens and an estimated cost for each model.
"""
import time

from google import genai

# USD per 1M tokens: input, output (Vertex AI, global).
PRICES = {
    "gemini-3.1-flash-lite": (0.25, 1.50),
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-3.5-flash": (1.50, 9.00),
    "gemini-3.8-flash": (0.75, 3.75),
    "gemini-3.1-pro-preview": (2.00, 12.00),
}
QUESTION = ("A shop sells pens at 12 rupees each and gives "
            "1 free pen for every 5 bought. How many pens "
            "do I get for 100 rupees? Answer in one line.")

client = genai.Client()
for model, (p_in, p_out) in PRICES.items():
    start = time.time()
    reply = client.models.generate_content(
        model=model, contents=QUESTION)
    secs = time.time() - start
    u = reply.usage_metadata
    think = u.thoughts_token_count or 0
    out = (u.candidates_token_count or 0) + think
    cost = (u.prompt_token_count * p_in + out * p_out) / 1e6
    print(f"{model:24} {secs:5.1f}s  think={think:4}"
          f"  out={out:4}  ${cost:.5f}")
    print("   ", reply.text.strip()[:70])
