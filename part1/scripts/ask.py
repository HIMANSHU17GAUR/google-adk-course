"""Ask a Gemini model one question, with no agent around it.

Run:  python ask.py "your question"
"""
import sys

from google import genai

client = genai.Client()  # uses your gcloud login (Vertex AI)

question = " ".join(sys.argv[1:]) or "Say hello in 5 words."
reply = client.models.generate_content(
    model="gemini-3.5-flash",
    contents=question,
)
print(reply.text.strip())
