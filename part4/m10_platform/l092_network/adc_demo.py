"""Where does a Google client library find credentials?
Application Default Credentials (ADC) look in three places,
in this order. Prints the kinds only, never the accounts.

    python adc_demo.py
"""
import datetime
import json
import os
from pathlib import Path

import google.auth
from google.auth.transport.requests import Request

KINDS = {"authorized_user": "a person's own login",
         "service_account": "a service account KEY FILE",
         "impersonated_service_account":
             "a person, impersonating a service account",
         "external_account": "workload identity federation"}


def kind_of(path):
    try:
        kind = json.loads(Path(path).read_text()).get("type")
    except (OSError, ValueError):
        return "unreadable"
    return f"{kind}: {KINDS.get(kind, '?')}"


env = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
print("1. GOOGLE_APPLICATION_CREDENTIALS:",
      kind_of(env) if env else "not set")
adc = Path.home() / ".config/gcloud" \
    / "application_default_credentials.json"
print("2. gcloud ADC file:",
      kind_of(adc) if adc.exists() else "none")
print("3. metadata server: only on Google Cloud (the "
      "attached service account, or the agent identity)")
creds, _ = google.auth.default()
print(f"\nchosen: {type(creds).__module__}."
      f"{type(creds).__name__}")
creds.refresh(Request())             # get an access token
now = datetime.datetime.now(datetime.timezone.utc)
expiry = creds.expiry.replace(tzinfo=datetime.timezone.utc)
print("access token: valid about "
      f"{(expiry - now).total_seconds() / 60:.0f} minutes; "
      f"refreshed automatically")
