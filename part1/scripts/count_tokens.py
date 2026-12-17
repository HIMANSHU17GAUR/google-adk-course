"""Count tokens, then see how many tokens one real call used.

Run:  python count_tokens.py "some text"
"""
import sys

from google import genai

client = genai.Client()
MODEL = "gemini-2.5-flash"
text = " ".join(sys.argv[1:]) or "Namaste! How are you today?"

count = client.models.count_tokens(model=MODEL, contents=text)
print(f"Text: {text!r}")
print(f"Tokens in this text: {count.total_tokens}")

reply = client.models.generate_content(
    model=MODEL, contents=text + " Answer in one line.")
use = reply.usage_metadata
print(f"Reply: {reply.text.strip()}")
print(f"Prompt tokens:   {use.prompt_token_count}")
print(f"Reply tokens:    {use.candidates_token_count}")
print(f"Thinking tokens: {use.thoughts_token_count or 0}")
print(f"Total billed:    {use.total_token_count}")
