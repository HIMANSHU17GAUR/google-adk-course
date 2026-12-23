"""Reads the design page and finds the holes in it."""
import sys

import yaml

DECIDERS = ("model", "code", "person")


def holes(design):
    if not design.get("never"):
        yield "no list of things it must never do"
    for name, value in design.get("promises", {}).items():
        if not isinstance(value, (int, float)):
            yield f"promise '{name}' is not a number"
    for job in design["jobs"]:
        name = job["name"]
        if job.get("decides") not in DECIDERS:
            yield f"{name}: nobody decides"
        if not job.get("if_it_fails"):
            yield f"{name}: no plan for failure"
        if not job.get("writes"):
            continue
        if job["decides"] == "model":
            yield f"{name}: the model changes data alone"
        if not job.get("guest_confirms"):
            yield f"{name}: changes data without asking"
        if not job.get("limit"):
            yield f"{name}: changes data without a limit"


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "design.yaml"
    found = list(holes(yaml.safe_load(open(path))))
    for hole in found:
        print("HOLE ", hole)
    print(f"{path}: {len(found)} holes")
