"""One model, different thinking levels.

Run:  python thinking_lab.py gemini-3.5-flash
"""
import sys
import time

from google import genai
from google.genai import types

args = sys.argv[1:]
model = args[0] if args else "gemini-3.5-flash"
QUESTION = ("A train leaves at 9:40 and takes 2h35m. A bus "
            "leaves at 10:05 and takes 1h50m. Which arrives "
            "first, and by how many minutes? One line.")
client = genai.Client()
for level in ["minimal", "low", "medium", "high"]:
    config = types.GenerateContentConfig(
        thinking_config=types.ThinkingConfig(
            thinking_level=level))
    start = time.time()
    try:
        r = client.models.generate_content(
            model=model, contents=QUESTION, config=config)
    except Exception as e:  # some levels are not supported
        print(f"{level:8} not supported: {str(e)[:50]}")
        continue
    think = r.usage_metadata.thoughts_token_count or 0
    print(f"{level:8} {time.time() - start:5.1f}s"
          f"  thinking tokens={think}")
