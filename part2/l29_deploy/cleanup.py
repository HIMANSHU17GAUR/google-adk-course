"""Deletes the demo engine and its sessions when done."""
import subprocess

import agentplatform

PROJECT = subprocess.run(
    ["gcloud", "config", "get-value", "project"],
    capture_output=True, text=True).stdout.strip()
client = agentplatform.Client(project=PROJECT,
                              location="us-central1")
NAME = "adk-course-refund"


def ours():
    return [e for e in client.runtimes.list()
            if e.api_resource.display_name == NAME]


for engine in ours():
    # force=True also deletes its sessions and memories
    client.runtimes.delete(name=engine.api_resource.name,
                           force=True)
    print(f"deleted: {NAME}")
print(f"still there: {len(ours())}")
