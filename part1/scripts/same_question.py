"""Ask the same question 3 times. Do the answers match?"""
from google import genai

client = genai.Client()
QUESTION = ("Suggest one name for a tea shop. "
            "Reply with the name only.")

for i in range(1, 4):
    reply = client.models.generate_content(
        model="gemini-3.5-flash", contents=QUESTION)
    print(f"Try {i}: {reply.text.strip()}")
