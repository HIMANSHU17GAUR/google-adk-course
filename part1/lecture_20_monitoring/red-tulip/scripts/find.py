"""A customer complains. What happened? python -m scripts.find watch.jsonl Hugo [seconds]"""

import sys
from datetime import datetime

from scripts.report import read
from watch.meter import short

file, name = sys.argv[1], sys.argv[2]
at_least = float(sys.argv[3]) if len(sys.argv) > 3 else 0
lines = [x for x in read(file) if x["user"] == short(name)]
slow = [x for x in lines if x["what"] == "answer" and x["seconds"] >= at_least]
print(f"{name} is {short(name)}: {len(slow)} answers with {at_least:.0f} seconds or more\n")
for answer in slow:
    clock = datetime.fromtimestamp(answer["time"]).strftime("%H:%M:%S")
    print(clock, answer["feature"], f"{answer['seconds']} s", "run", answer["run"][:10])
    for x in lines:
        if x["run"] == answer["run"] and x["what"] != "answer":
            what = x.get("tool") or x["model"]
            print(f"    {what:<24}{x['seconds']:>5.1f} s   {'broken: ' + x['broken'] if 'broken' in x else ''}")
