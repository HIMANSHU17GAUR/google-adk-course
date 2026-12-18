"""Every instruction adk optimize tried, with its validation score.

    python show_candidates.py           # one row per candidate
    python show_candidates.py --best    # the winning instruction
"""
import json
import re
import sys
import textwrap
from pathlib import Path

RUNS = Path("runs")
log = (RUNS / "run_log.txt").read_text()
prompts = [c["agent_prompt"] for c in
           json.loads((RUNS / "candidates.json").read_text())]
valset = json.loads(
    Path("support_weak/validation.evalset.json").read_text())
cases = [c["eval_id"] for c in valset["eval_cases"]]

base = re.search(r"Base program full valset score: ([\d.]+)", log)
scores = [float(base[1])] + [float(s) for s in re.findall(
    r"Valset score for new program: ([\d.]+)", log)]
per_case = [None] + [dict(re.findall(r"(\d+): ([\d.]+)", m))
                     for m in re.findall(
    r"Individual valset scores for new program: \{(.*)\}", log)]
best = max(range(len(scores)), key=lambda i: (scores[i], -i))

if "--best" in sys.argv:
    print(f"program {best}, validation {scores[best]:.2f}\n")
    for line in prompts[best].splitlines():
        indent = len(line) - len(line.lstrip())
        print(textwrap.fill(line, 100,
                            subsequent_indent=" " * (indent + 2))
              or "")
    sys.exit()

print("program".ljust(10) + "words".rjust(7)
      + "validation".rjust(13) + "   failed on")
for i, prompt in enumerate(prompts):
    if per_case[i] is None:
        failed = "(not logged for the start)"
    else:
        failed = ", ".join(cases[int(k)] for k, v
                           in per_case[i].items() if float(v) < 1)
    name = f"{i} start" if i == 0 else str(i)
    mark = "  <- best" if i == best else ""
    print(name.ljust(10) + str(len(prompt.split())).rjust(7)
          + f"{scores[i]:.2f}".rjust(13) + "   " + failed + mark)
