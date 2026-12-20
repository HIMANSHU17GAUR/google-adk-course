"""Shared settings for the module 6 cloud scripts. Resource
names are printed masked: no project or organisation."""
import os
import re
import subprocess

LOCATION = "us"
SECRET_ID = "course-rotation-demo"
KEY_RING = "course-adk-part4"
KEY_ID = "vault-key"
LABELS = {"course": "adk-part4"}


def project():
    p = os.getenv("GOOGLE_CLOUD_PROJECT", "").strip()
    return p or subprocess.run(
        ["gcloud", "config", "get-value", "project"],
        capture_output=True, text=True).stdout.strip()


def masked(text):
    """Hide project ids, numbers and the organisation."""
    text = str(text).replace(project(), "PROJECT")
    text = re.sub(r"org-\d+", "org-ORGANISATION", text)
    return re.sub(r"\d{6,}", lambda m: "*" * 8, text)


def hide(value):
    """A secret's shape and last four, never all of it."""
    return value[:8] + "****" + value[-4:] if value else "-"
