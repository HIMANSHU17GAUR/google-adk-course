"""Module 13 drill: take module 13's agent from candidate to
an approved release that Gemini Enterprise may list, with
every governance step from this module. The release gate's
live sample uses the real model.

    python m13_report.py
"""
import contextlib
import io
import json
import subprocess
import sys
from datetime import date

import yaml

from governance import dossier, ge_admission
from governance.inventory import HOME, build
from governance.policy_check import violations
from governance.tiers import check, tier

AGENT = "backoffice.agent_m13"
SIGNERS = [{"role": "owner",
            "who": "ops-platform@shop.example"},
           {"role": "security", "who": "appsec@shop.example"},
           {"role": "business",
            "who": "head-of-support@shop.example"}]


def in_months(day, n):
    month = day.month - 1 + n
    return date(day.year + month // 12, month % 12 + 1,
                min(day.day, 28))


def main():
    steps = []
    inventory = build()[0]
    entry = next(e for e in inventory if e["module"] == AGENT)
    level, why = tier(entry)
    shadow = sum(not e["registered"] for e in inventory)
    steps.append(("1 inventory", True,
                  f"{len(inventory)} agents, {shadow} "
                  f"unregistered; ours is tier {level}"))
    ours = [r for a, r, _ in violations()
            if a == AGENT.split(".")[-1]]
    steps.append(("2 policy as code", not ours,
                  f"{len(ours)} violations for this agent"))
    subprocess.run([sys.executable, "-m", "ci.gate", "m13"],
                   cwd=HOME, capture_output=True)
    gate = json.loads((HOME / "runs" / "gate_m13.json")
                      .read_text())
    passed = [k for k, v in gate["checks"].items() if v[0]]
    steps.append(("3 release gate", gate["ship"],
                  f"{len(passed)} of {len(gate['checks'])} "
                  f"checks pass"))
    approvals = yaml.safe_load(
        (HOME / "governance" / "approvals.yaml").read_text())
    if all(ok for _, ok, _ in steps):
        today = date.today()
        approvals[AGENT] = {
            "fingerprint": entry["fingerprint"],
            "approved_by": SIGNERS, "date": today,
            "expires": in_months(today, 6)}
        (HOME / "runs" / "approvals_signed.yaml").write_text(
            yaml.safe_dump(approvals, sort_keys=False))
    ok, text = check(entry, level, approvals, date.today())
    steps.append(("4 approval", ok, text))
    _, files, digest = dossier.save(AGENT, approvals)
    steps.append(("5 dossier", True, f"{files} files hashed, "
                  f"sha256 {digest[:12]}"))
    quiet = io.StringIO()
    with contextlib.redirect_stdout(quiet):
        ge_admission.main(approvals)
    verdict = quiet.getvalue().split("\n")[0]
    steps.append(("6 Gemini Enterprise", "ADMIT" in verdict,
                  verdict))
    for name, passed, detail in steps:
        print(f"{'pass' if passed else 'FAIL'}  {name:<22}"
              f"{detail}")
    print("\nleft for people: roles (ISO A.3), AI literacy "
          "(Art 4), incident reporting (Art 73)")


if __name__ == "__main__":
    main()
