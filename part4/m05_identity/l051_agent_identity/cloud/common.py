"""Shared settings for the lesson 51 cloud scripts. Names of
resources are printed masked: no project or organisation."""
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCATION = "us-central1"
SECRET_ID = "course-supplier-key"
STATE = HERE / ".engine"            # engine name, not in git


def project():
    p = os.getenv("GOOGLE_CLOUD_PROJECT", "").strip()
    return p or subprocess.run(
        ["gcloud", "config", "get-value", "project"],
        capture_output=True, text=True).stdout.strip()


def secret_name():
    return (f"projects/{project()}/secrets/{SECRET_ID}"
            "/versions/latest")


def masked(text):
    """Hide project ids, numbers and the organisation."""
    text = text.replace(project(), "PROJECT")
    text = re.sub(r"org-\d+", "org-ORGANISATION", text)
    return re.sub(r"\d{6,}", lambda m: "*" * 8, text)
