"""A question to a model, without any agent. This is what ADK does for you."""

from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()
MODEL = "gemini-3.8-flash"

answer = client.models.generate_content(
    model=MODEL, contents="My coffee machine K-104 shows E07. What does it mean?"
)
print("1.", answer.text.strip()[:260], "\n")

answer = client.models.generate_content(model=MODEL, contents="Which machine did I ask about?")
print("2.", answer.text.strip()[:260])
