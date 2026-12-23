"""Makes front_desk_log.csv: one invented day."""
import csv
import random

# what guests ask, how many times today, minutes each time
DAY = [
    ("question", "What time is breakfast?", 58, (1, 2)),
    ("availability", "Is a room free on Friday?", 41, (2, 5)),
    ("booking", "Please book it for me", 23, (5, 9)),
    ("change", "Can I arrive one day later?", 17, (4, 8)),
    ("room problem", "The shower is cold", 14, (3, 7)),
    ("cancel", "I need to cancel", 9, (3, 6)),
    ("complaint", "I want my money back", 5, (12, 25)),
    ("emergency", "My father is not well", 1, (10, 10)),
]

if __name__ == "__main__":
    dice = random.Random(6)          # the same day every time
    rows = [(need, text, dice.randint(*minutes))
            for need, text, times, minutes in DAY
            for _ in range(times)]
    dice.shuffle(rows)
    with open("front_desk_log.csv", "w", newline="") as file:
        out = csv.writer(file)
        out.writerow(("need", "guest", "minutes"))
        out.writerows(rows)
    print(f"{len(rows)} requests written")
