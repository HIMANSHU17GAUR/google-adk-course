"""Review two Dockerfiles for the back office: the first
version and a hardened one. Static checks only; on Google
Cloud, Artifact Registry scanning and Binary Authorization
take over after the build.

    python dockerfile_review.py
"""
import re
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent / "deploy"
RULES = [   # (severity, finding, test on the whole file)
    ("high", "secret baked into an image layer",
     lambda t: re.search(r"^(ENV|ARG) \w*(KEY|SECRET|TOKEN)"
                         r"\w*=", t, re.M | re.I)),
    ("high", "runs as root (no USER)",
     lambda t: not re.search(r"^USER (?!root)", t, re.M)),
    ("high", "ADK dev UI as the entrypoint",
     lambda t: re.search(r'"adk", "web"', t)),
    ("high", "pipes a downloaded script into a shell",
     lambda t: re.search(r"curl[^|\n]*\|\s*(ba)?sh", t)),
    ("medium", "base image not pinned by digest",
     lambda t: re.search(r"^FROM (?!.*@sha256)", t, re.M)),
    ("medium", "copies the whole folder (.env too?)",
     lambda t: re.search(r"^COPY \. \.", t, re.M)),
    ("medium", "dependencies not pinned with hashes",
     lambda t: "pip install" in t and "--require-hashes"
     not in t),
    ("low", "full OS image with shell and tools",
     lambda t: not re.search(r"distroless|-slim", t)),
]
WEIGHT = {"high": 3, "medium": 2, "low": 1}


def review(path):
    text = path.read_text()
    return [(sev, what) for sev, what, test in RULES
            if test(text)]


def main():
    for path in sorted(DEPLOY.glob("Dockerfile.*")):
        found = review(path)
        score = sum(WEIGHT[s] for s, _ in found)
        print(f"\n{path.name}  (risk score {score})")
        for severity, what in found:
            print(f"  [{severity:<6}] {what}")
        if not found:
            print("  nothing found")


if __name__ == "__main__":
    main()
