"""Give the agent's identity one role on one secret, or take
it away. Nothing else in the project changes.

    python grant.py
    python grant.py --revoke
"""
import subprocess
import sys

import agentplatform

from common import (LOCATION, SECRET_ID, STATE, masked,
                    project)

ROLE = "roles/secretmanager.secretAccessor"


def member():
    client = agentplatform.Client(
        project=project(), location=LOCATION,
        http_options=dict(api_version="v1beta1"))
    remote = client.runtimes.get(name=STATE.read_text())
    return "principal://" + \
        remote.api_resource.spec.effective_identity


if __name__ == "__main__":
    verb = ("remove" if "--revoke" in sys.argv else "add") \
        + "-iam-policy-binding"
    who = member()
    print(f"{verb}: {ROLE}")
    print(f"  on:  secret {SECRET_ID}")
    print(f"  for: {masked(who)}")
    r = subprocess.run(
        ["gcloud", "secrets", verb, SECRET_ID,
         f"--member={who}", f"--role={ROLE}",
         f"--project={project()}", "--format=value(etag)"],
        capture_output=True, text=True)
    print("done" if r.returncode == 0
          else masked(r.stderr)[-300:])
