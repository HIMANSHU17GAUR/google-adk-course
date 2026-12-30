"""Is everything fine? If not, somebody has to know it: python -m scripts.alarm watch.jsonl"""

import sys

from scripts.report import late, read

LIMITS = [  # name, limit, what a person should do first
    ("broken tools in percent", 5, "Look at the tool. Does the partner have a problem?"),
    ("seconds, 95 of 100", 6, "Take one slow run, and look at its trace."),
    ("dollars for 1000 answers", 0.60, "Compare the features with the last release."),
]


def values(lines: list[dict]) -> list[float]:
    answers = [x["seconds"] for x in lines if x["what"] == "answer"]
    tools = [x for x in lines if x["what"] == "tool"]
    broken = sum("broken" in x for x in tools)
    dollars = sum(x.get("dollars", 0) for x in lines)
    return [
        100 * broken / max(len(tools), 1),
        late(answers, 0.95),
        1000 * dollars / max(len(answers), 1),
    ]


def main(*files) -> int:
    lines, alarms = read(*files), 0
    if not any(x["what"] == "answer" for x in lines):
        print("ALARM  there is not a single answer. Is the agent still alive?")
        return 1
    for (name, limit, todo), value in zip(LIMITS, values(lines)):
        bad = value > limit
        alarms += bad
        print(f"{'ALARM' if bad else 'ok':<7}{name:<26}{value:>7.2f}   limit {limit}")
        if bad:
            print(f"       -> {todo}")
    return 1 if alarms else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
