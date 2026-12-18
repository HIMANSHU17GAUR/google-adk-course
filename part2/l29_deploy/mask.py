"""Hides project ids, numbers, accounts and resource ids."""
import re
import subprocess
import sys


def gcloud(*args):
    done = subprocess.run(["gcloud", *args],
                          capture_output=True, text=True)
    return done.stdout.strip()


project = gcloud("config", "get-value", "project")
number = gcloud("projects", "describe", project,
                "--format=value(projectNumber)")
account = gcloud("config", "get-value", "account")
SECRETS = [(project, "YOUR_PROJECT"), (number, "123456789"),
           (account, "you@example.com")]

for line in sys.stdin:
    for secret, label in SECRETS:
        if secret:
            line = line.replace(secret, label)
    line = re.sub(r"(reasoningEngines|agent-engines)/\d+",
                  r"\1/ENGINE_ID", line)
    line = re.sub(r"\b\d{10,}\b", "ID", line)
    line = re.sub(r"[\w.+-]+@[\w-]+\.iam\.gservice\S+",
                  "agent-sa@YOUR_PROJECT.iam", line)
    print(line, end="", flush=True)
