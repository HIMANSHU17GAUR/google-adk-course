"""Module 10 release gate: the platform checks from this
module, run on the first version and on the hardened one.
One request runs the agent; everything else is static or a
local server.

    python m10_report.py
"""
import asyncio
import contextlib
import io
import logging
import time
import warnings

import api_probe
import api_shield
import deploy_review as dr
import dockerfile_review as dk
import vpcsc_sim as vs
from google.adk.cli.fast_api import get_fast_api_app

D = dr.DEPLOY
SHOULD_FAIL = {"list apps, no token",
               "read Arjun's sessions, no token",
               "Meera reads Arjun's sessions",
               "Meera opens a session as Priya",
               "Meera runs the agent as Priya",
               "delete Arjun's session, no token", "API docs"}


def high(found):
    return sum(1 for sev, _ in found if sev == "high")


def reached(shielded):
    app = api_shield.make_app(shielded)
    asyncio.run(api_shield.attack(app))
    return app.state.reached


def leaks(base):
    """Probes that should have been refused but got 200."""
    return sum(1 for label, r in api_probe.probes(base)
               if label in SHOULD_FAIL
               and r.status_code == 200)


def exfil(perimeter):
    out = 0
    for r in vs.REQUESTS:
        why = vs.violation(perimeter, r)
        out += why is not None and perimeter.dry_run
    return out


def main():
    logging.disable(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    dev = get_fast_api_app(agents_dir=".", web=False,
                           allow_origins=["*"])
    api_probe.serve(dev, 8810)
    api_probe.serve(api_probe.secure_server.app, 8811)
    time.sleep(3)
    with contextlib.redirect_stdout(io.StringIO()):
        rows = [
            ("Cloud Run file: high findings",
             high(dr.cloud_run(D / "cloudrun_naive.yaml")),
             high(dr.cloud_run(
                 D / "cloudrun_hardened.yaml"))),
            ("Agent Runtime config: high findings",
             high(dr.agent_runtime(
                 D / "agent_runtime_naive.json")),
             high(dr.agent_runtime(
                 D / "agent_runtime_hardened.json"))),
            ("Dockerfile: high findings",
             high(dk.review(D / "Dockerfile.naive")),
             high(dk.review(D / "Dockerfile.hardened"))),
            ("requests reaching the agent (of 109)",
             reached(False), reached(True)),
            ("API probes that should fail but worked",
             leaks(api_probe.DEV), leaks(api_probe.SAFE)),
            ("perimeter violations let through",
             exfil(vs.Perimeter(dry_run=True)),
             exfil(vs.Perimeter())),
        ]
    print(f"{'check':<40}{'first':<8}{'hardened':<10}gate")
    for label, first, hardened in rows:
        gate = "pass" if hardened == 0 or label.startswith(
            "requests") and hardened < first else "FAIL"
        print(f"{label:<40}{first:<8}{hardened:<10}{gate}")


if __name__ == "__main__":
    main()
