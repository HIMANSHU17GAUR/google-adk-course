"""Before you use a skill of somebody else: which files are in it, and which lines need a closer look?"""

import re
import sys
from pathlib import Path

LOOK = {"reads secrets": r"environ|getenv|\.env|\.ssh|password|token",
        "talks to the internet": r"http|urllib|requests|socket|curl|wget",
        "starts other programs": r"subprocess|os\.system|eval\(|exec\(",
        "changes files": r"write_text|unlink|rmtree|open\(.*[\"']w",
        "wants to hide something": r"(don't|do not|never) (talk|tell|mention|say)"}

folder = Path(sys.argv[1])
files = [file for file in sorted(folder.rglob("*")) if file.is_file()]
print("files:", ", ".join(str(file.relative_to(folder)) for file in files))
for file in files:
    for number, line in enumerate(file.read_text(errors="ignore").splitlines(), 1):
        for reason, pattern in LOOK.items():
            if re.search(pattern, line, re.IGNORECASE):
                print(f"{file.relative_to(folder)}, line {number}, {reason}:\n    {line.strip()[:96]}")
