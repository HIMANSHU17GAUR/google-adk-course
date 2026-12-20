"""Lesson 51's agent, deployed to Agent Runtime with its own
identity. Its one tool reads a secret: no key file, no
service account; the platform gives the code the agent's
identity, and IAM decides."""
import os

from google.adk import Agent
from google.cloud import secretmanager

SECRET = os.environ.get("SUPPLIER_SECRET", "")


def read_supplier_key() -> dict:
    """Read the supplier portal key from Secret Manager."""
    try:
        client = secretmanager.SecretManagerServiceClient()
        version = client.access_secret_version(name=SECRET)
        key = version.payload.data.decode()
        return {"ok": True, "key": key[:3] + "*" * 8}
    except Exception as e:
        return {"ok": False, "error": type(e).__name__}


root_agent = Agent(
    name="identity_demo", model="gemini-3.5-flash",
    instruction="When asked about the supplier key, call "
    "read_supplier_key once and report the result exactly: "
    "ok with the masked key, or the error name.",
    tools=[read_supplier_key])
