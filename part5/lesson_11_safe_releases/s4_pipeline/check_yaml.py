"""Reads the two pipeline files on the laptop. Are they careful?

python check_yaml.py        it starts nothing in the cloud
"""

import re
from pathlib import Path

import yaml

CLOUD = Path("cloudbuild.yaml")
GITHUB = Path(".github/workflows/staydesk.yml")


def steps_of(path):
    """All steps in their order, each one as a short text."""
    plan = yaml.safe_load(path.read_text())
    if "steps" in plan:
        return [str(step) for step in plan["steps"]]
    jobs = plan["jobs"].values()
    return [str(step) for job in jobs for step in job["steps"]]


def place(steps, word):
    """The number of the first step with this word."""
    return next(i for i, step in enumerate(steps) if word in step)


def check(path):
    text, steps = path.read_text(), steps_of(path)
    gate = place(steps, "steps.sh gate")
    live = place(steps, "staydesk'")
    tools = re.findall(r"(?:uses|name): (\S+[/:]\S+)", text)
    exact = [tool for tool in tools if re.search("[@:]", tool)]
    return {
        "steps": len(steps),
        "tests before the gate": place(steps, "sh tests") < gate,
        "gate before the cloud": gate < live,
        "no key and no password in it": not re.search(
            r"credentials_json|PRIVATE KEY|AIza|password:", text
        ),
        "tools with a version": f"{len(exact)} of {len(tools)}",
        "no box called latest": ":latest" not in text,
        "starts without guests": bool(
            re.search(
                "--no-traffic|no_traffic': True", steps[live]
            )
        ),
    }


def main():
    cloud, github = check(CLOUD), check(GITHUB)
    say = {True: "yes", False: "NO"}
    print(f"{'':<31}{'Cloud Build':<14}GitHub Actions")
    for rule in cloud:
        a, b = (f[rule] for f in (cloud, github))
        if isinstance(a, bool):
            a, b = say[a], say[b]
        print(f"{rule:<31}{a!s:<14}{b}")


if __name__ == "__main__":
    main()
