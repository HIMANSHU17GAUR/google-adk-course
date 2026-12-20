"""Three identities in one request. Who is the person, who is
the agent, and which credential does each tool call use?

    python whoami.py
"""
import google.auth

from identity import idp
from oauth import portal


def person():
    token = idp.issue("priya")
    claims = idp.verify(token)
    print("1. the person (from a signed ID token)")
    for k in ("iss", "sub", "role", "aud"):
        print(f"     {k:<5} {claims[k]}")


def agent():
    creds, _ = google.auth.default()
    kind = type(creds).__module__.split(".")[-1] + "." + \
        type(creds).__name__
    print("2. the agent's own identity (Application Default "
          "Credentials)")
    print(f"     type  {kind}")
    print("     here: the developer's gcloud login;")
    print("     deployed: a service account, or the agent's")
    print("     own agent identity")


def tools():
    print("3. the credential each tool uses")
    rows = [("get_order, refund",
             "the agent's database access",
             "checked against the person's role"),
            ("supplier_orders", "the person's OAuth token",
             f"scopes granted on {portal.URL[7:]}"),
            ("Gemini model calls", "the agent's identity",
             "never the person's")]
    for tool, cred, note in rows:
        print(f"     {tool:<20}{cred:<30}{note}")


if __name__ == "__main__":
    person()
    agent()
    tools()
