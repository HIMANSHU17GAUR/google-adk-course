"""The version record: which StayDesk is this, exactly?

python record.py v1        prints it, and keeps records/v1.json
"""

import hashlib
import json
import platform
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

from listener import what_the_model_gets
from staydesk.agent import MODEL, root_agent
from staydesk.answering import reader


def mark(text):
    """The same text has the same mark, always."""
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def git(*words):
    done = subprocess.run(["git", *words], capture_output=True)
    return done.stdout.decode().strip()


def commit():
    """An unsaved change is no version. So we say it."""
    unsaved = " + unsaved" if git("status", "--porcelain") else ""
    return git("rev-parse", "--short=7", "HEAD") + unsaved


def record():
    prompt, forms = what_the_model_gets(root_agent)
    read, _ = what_the_model_gets(reader)
    names = [form["name"] for form in forms]
    papers = sorted(Path("documents").glob("*.md"))
    papers = "".join(p.name + p.read_text() for p in papers)
    lock = Path("requirements.lock").read_text()
    return {
        "commit": commit(),
        "model": MODEL,
        "prompt": f"{mark(prompt)}, {len(prompt)} letters",
        "model, reader": reader.model,
        "prompt, reader": f"{mark(read)}, {len(read)} letters",
        "tools": ", ".join(names),
        "tool forms": mark(json.dumps(forms)),
        "documents": mark(papers),
        "packages": f"{mark(lock)}, {lock.count('==')} packages",
        "python, adk": f"{platform.python_version()}, "
        + version("google-adk"),
    }


if __name__ == "__main__":
    now = record()
    for part, value in now.items():
        print(f"{part:<16}{value}")
    Path("records").mkdir(exist_ok=True)
    Path("records", sys.argv[1] + ".json").write_text(
        json.dumps(now, indent=2)
    )
