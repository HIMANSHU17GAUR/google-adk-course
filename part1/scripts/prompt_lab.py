"""Same task, two prompts: see what a clear prompt changes."""
from google import genai
from google.genai import types

client = genai.Client()

VAGUE = "Write about our cafe."
CLEAR = """You are a friendly copywriter.
Task: write a welcome line for a small tea cafe.
Audience: office workers on a lunch break.
Format: one sentence, under 20 words, no emojis."""

for name, prompt in [("VAGUE", VAGUE), ("CLEAR", CLEAR)]:
    reply = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.7),
    )
    text = reply.text.strip().replace("\n\n", "\n")
    print(f"--- {name} prompt ---")
    print(text[:420] + (" ..." if len(text) > 420 else ""))
    print()
