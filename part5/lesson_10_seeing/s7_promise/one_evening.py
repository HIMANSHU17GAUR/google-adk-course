"""When does each alert ring on the evening of the logs?"""

from alerts import RULES, alarms, clock, count
from evening import evening

START = 21 * 60 + 10  # you know it from the hour table


def only_garden_rooms(lines):
    """The same rules, but we look at one tool of one hotel."""
    for line in lines:
        if line.get("tool") == "check_rooms":
            if line["hotel"] == "garden":
                yield {**line, "message": "answer"}


def report(name, found):
    false = [clock(a) for a, _ in found if a < START]
    real = "never"
    for a, b in found:
        if a < START <= b:
            real = f"was ringing since {clock(a)}"
            break
        if a >= START:
            real = f"{clock(a)}, after {a - START} min"
            break
    print(f"{name:<14}{', '.join(false) or '-':<24}{real}")


if __name__ == "__main__":
    lines = evening()
    print("generated data; the trouble starts at", clock(START))
    print(f"{'alert':<14}{'false alarms':<24}the real alarm")
    for rule in RULES:
        report(rule, alarms(*count(lines), rule))
    print("the same, only for check_rooms of the Garden:")
    small = list(only_garden_rooms(lines))
    for rule in ("fast", "slow"):
        report(rule, alarms(*count(small), rule))
