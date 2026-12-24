"""What should we build first? Count, then decide."""
import csv
from collections import defaultdict

# what happens if the answer is wrong
RISK = {
    "question": "low", "availability": "low",
    "booking": "medium", "change": "medium",
    "cancel": "medium", "room problem": "medium",
    "complaint": "high", "emergency": "high",
}


def decide(share, risk):
    if risk == "high":
        return "a person, always"
    if risk == "medium":
        return "agent asks, code decides"
    return "agent alone" if share >= 0.10 else "later"


if __name__ == "__main__":
    minutes, times = defaultdict(int), defaultdict(int)
    for row in csv.DictReader(open("front_desk_log.csv")):
        minutes[row["need"]] += int(row["minutes"])
        times[row["need"]] += 1
    total = sum(minutes.values())
    print(sum(times.values()), "requests,",
          round(total / 60, 1), "hours\n")
    print("need           times  minutes  share  who")
    ranked = sorted(minutes, key=minutes.get, reverse=True)
    for need in ranked:
        share = minutes[need] / total
        print(f"{need:14}{times[need]:6}{minutes[need]:9}"
              f"{share:7.0%}  {decide(share, RISK[need])}")
