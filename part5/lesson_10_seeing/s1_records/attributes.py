"""What does ADK write on each span? One example for each kind.

python attributes.py generate_content
"""

import sys

from keep import one_answer

KIND = sys.argv[1]
found, _ = one_answer("What does a garden-double cost?")
span = next(s for s in found if s.name.startswith(KIND))
print("stand-in model; the span:", span.name)
for key, value in span.attributes.items():
    if isinstance(value, tuple):
        value = ", ".join(value)
    text = str(value)
    if len(text) > 40:
        text = f"{text[:26]} ... ({len(text)} letters)"
    print(f"  {key:<34}{text}")
