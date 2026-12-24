"""One real answer, and the small bill that came with it.

python look.py
"""

import json
from pathlib import Path

from google.genai import types
from prices import cents

FILE = Path(__file__).with_name("one_answer.json")
answer = json.loads(FILE.read_text())
used = types.GenerateContentResponseUsageMetadata(
    **answer["usage_metadata"]
)
model = answer["model_version"]
read = used.prompt_token_count or 0
thought = used.thoughts_token_count or 0
said = used.candidates_token_count or 0

print("One real answer to the shop assistant of Part 3")
print("model_version             ", model)
for name in (
    "prompt_token_count",
    "cached_content_token_count",
    "thoughts_token_count",
    "candidates_token_count",
    "total_token_count",
):
    print(f"{name:<27}{getattr(used, name)}")
print(f"{'traffic_type':<27}{used.traffic_type.value}")
print(f"input       {cents(model, read, 0):.3f} cents")
print(f"thinking    {cents(model, 0, thought):.3f} cents")
print(f"answer      {cents(model, 0, said):.3f} cents")
both = cents(model, read, thought + said)
print(f"together    {both:.3f} cents")
