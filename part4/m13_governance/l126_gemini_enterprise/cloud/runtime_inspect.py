"""Read-only: the security settings of this course's Agent
Runtime instances (display names starting "course-"), as the
API reports them. Ids and accounts are masked; env values
are never printed. Other instances in the project are
skipped.

    python cloud/runtime_inspect.py
"""
import os
import re

import google.auth
from google.auth.transport.requests import AuthorizedSession

LOCATION = "us-central1"
HOST = f"https://{LOCATION}-aiplatform.googleapis.com"
API = (HOST + "/v1beta1/projects/{p}/locations/"
       + LOCATION + "/reasoningEngines")


def mask(text):
    text = re.sub(r"\d{6,}", "<number>", str(text))
    project = os.environ.get("GOOGLE_CLOUD_PROJECT", "")
    if project:
        text = text.replace(project, "<project>")
    return re.sub(r"[\w.+-]+@[\w.-]+", "<account>", text)


def engines():
    creds, project = google.auth.default()
    session = AuthorizedSession(creds)
    project = os.environ.get("GOOGLE_CLOUD_PROJECT", project)
    reply = session.get(API.format(p=project))
    reply.raise_for_status()
    found = reply.json().get("reasoningEngines", [])
    return [e for e in found
            if e.get("displayName", "").startswith("course-")]


def names(items):
    return [v["name"] for v in items] or "none"


def report(e):
    spec = e.get("spec", {})
    dep = spec.get("deploymentSpec", {})
    psc = dep.get("pscInterfaceConfig")
    rows = {
        "identity": spec.get("identityType")
        or ("service account" if spec.get("serviceAccount")
            else "default service agent"),
        "CMEK": "yes" if e.get("encryptionSpec") else "no",
        "PSC interface": "yes" if psc else "no",
        "env names": names(dep.get("env", [])),
        "secret env": names(dep.get("secretEnv", [])),
        "max instances": dep.get("maxInstances", "default"),
    }
    return rows


def main():
    found = engines()
    print(f"course instances in <project>/{LOCATION}: "
          f"{len(found)}")
    for e in found:
        print(f"\n{e.get('displayName')}  "
              f"({mask(e['name']).split('/')[-1]})")
        for key, value in report(e).items():
            print(f"  {key:<14}{mask(value)}")


if __name__ == "__main__":
    main()
