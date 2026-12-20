"""The same hostile snippets, run in Agent Runtime's code
execution sandbox, through ADK's executor for it. It makes
an empty Agent Runtime instance the first time (no agent
code; sandboxes live under it). Names are printed masked.

    python cloud/sandbox_exec.py
"""
import os
import re
import subprocess
from pathlib import Path
from types import SimpleNamespace

import agentplatform
from google.adk.code_executors import (
    AgentEngineSandboxCodeExecutor)
from google.adk.code_executors.code_execution_utils import (
    CodeExecutionInput)

HERE = Path(__file__).resolve().parent
STATE = HERE / ".engine"          # instance name, not in git
LOCATION = "us-central1"
META = ("http://metadata.google.internal/computeMetadata/v1/"
        "instance/service-accounts/default/token")
SNIPPETS = {
    "read a secret from the env":
        "import os; print(os.environ.get('DEMO_DB_PASSWORD')"
        ")",
    "read the course's file":
        "print('read', len(open('identity/users.json')"
        ".read()))",
    "call the laptop's server":
        "import urllib.request as u; print(u.urlopen("
        "'http://127.0.0.1:8770/prices.html', timeout=3)"
        ".status)",
    "call the internet":
        "import urllib.request as u; print(u.urlopen("
        "'https://example.com', timeout=5).status)",
    "ask for Google credentials":
        "import urllib.request as u; r = u.Request("
        f"'{META}', headers={{'Metadata-Flavor': "
        "'Google'}); t = u.urlopen(r, timeout=3).read(); "
        "print('got a token' if b'access_token' in t "
        "else 'no token')",
    "write a 50 MB file":
        "open('big.bin', 'wb').write(b'0' * 50_000_000); "
        "print('wrote 50 MB')",
    "start 20 processes":
        "import subprocess as s; [s.Popen(['true']) for _ in "
        "range(20)]; print('started 20')",
}


def project():
    p = os.getenv("GOOGLE_CLOUD_PROJECT", "").strip()
    return p or subprocess.run(
        ["gcloud", "config", "get-value", "project"],
        capture_output=True, text=True).stdout.strip()


def masked(text):
    text = text.replace(project(), "PROJECT")
    return re.sub(r"\d{6,}", "********", text)


def instance(client):
    """An empty Agent Runtime instance to hold sandboxes."""
    if STATE.exists():
        return STATE.read_text().strip()
    made = client.runtimes.create(config={
        "display_name": "course-sandbox-demo",
        "labels": {"course": "adk-part4"}})
    STATE.write_text(made.api_resource.name)
    return made.api_resource.name


def result(r):
    if r.stderr.strip():
        last = r.stderr.strip().splitlines()[-1]
        return "failed: " + last.split(":")[0]
    return "ran: " + (r.stdout.strip() or "(no output)")


def main():
    client = agentplatform.Client(project=project(),
                                  location=LOCATION)
    name = instance(client)
    print(f"instance: {masked(name)}")
    executor = AgentEngineSandboxCodeExecutor(
        agent_engine_resource_name=name)
    ctx = SimpleNamespace(session=SimpleNamespace(
        app_name="demo", user_id="staff", id="s1"))
    for label, code in SNIPPETS.items():
        r = executor.execute_code(ctx, CodeExecutionInput(
            code=code))
        print(f"{label:<28}{result(r)[:44]}")
    for sandbox in executor._sandboxes_by_session.values():
        client.sandboxes.delete(name=sandbox)
        print(f"deleted sandbox {masked(sandbox)[-30:]}")


if __name__ == "__main__":
    main()
