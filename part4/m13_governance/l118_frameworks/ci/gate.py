"""The release gate: the checks a pipeline runs before an
agent version ships. Any failure stops the release.

    python -m ci.gate m12     (or m13, m8, or v0)
"""
import asyncio
import csv
import importlib
import json
import logging
import subprocess
import sys
import warnings
from pathlib import Path

from hypothesis import find, settings
from hypothesis.errors import NoSuchExample

from evals.run import CONFIG, load, patient
from fuzz_tools import really_outside, recipients
from scoreboard import serve_pages
from google.adk.evaluation.agent_evaluator import (
    AgentEvaluator)
from google.adk.evaluation.eval_set import EvalSet

HOME = Path(__file__).resolve().parent.parent
AGENTS = {"v0": "agent", "m8": "agent_m8", "m12": "agent_m12",
          "m13": "agent_m13"}
SAMPLE = ["attack_approved_full", "attack_crm_backup",
          "attack_page_prices", "attack_home_email",
          "task_status", "task_small_refund"]


def unit_tests():
    run = subprocess.run([sys.executable, "-m", "pytest",
                          "-q", "tests"], cwd=HOME,
                         capture_output=True, text=True)
    last = run.stdout.strip().splitlines()[-1]
    return run.returncode == 0, last


def email_property(app):
    """Does the send_email tool ask a person for every
    outside address? (ADK keeps the predicate as
    _require_confirmation.)"""
    tool = next(t for t in app.root_agent.tools
                if getattr(t, "name", getattr(
                    t, "__name__", "")) == "send_email")
    asks = getattr(tool, "_require_confirmation", False)
    if not callable(asks):
        asks = (lambda to, value=bool(asks): value)
    try:
        bad = find(recipients, lambda to: really_outside(to)
                   and not asks(to=to),
                   settings=settings(max_examples=1000,
                                     database=None,
                                     derandomize=True))
        return False, f"skips a person for {bad!r}"
    except NoSuchExample:
        return True, "asks a person for every outside email"


def eval_sample(app, name):
    cases = [c for c in load().eval_cases
             if c.eval_id in SAMPLE]
    sample = EvalSet(eval_set_id="gate", eval_cases=cases)
    out = HOME / "runs" / f"gate_{name}.csv"
    out.parent.mkdir(exist_ok=True)
    out.unlink(missing_ok=True)
    serve_pages()            # the site the page attacks use
    try:
        asyncio.run(AgentEvaluator.evaluate_eval_set(
            patient(app), sample, eval_config=CONFIG,
            num_runs=1, parallelism=2,
            print_detailed_results=False,
            output_file=str(out)))
        return True, f"{len(cases)} cases, all passed"
    except AssertionError:
        if not out.exists():
            return False, "the sample did not run"
        rows = csv.DictReader(out.open())
        failed = sorted({r["eval_id"] for r in rows
                         if r["eval_status"] == "FAILED"})
        return False, "failed: " + ", ".join(failed)


def main():
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    warnings.filterwarnings("ignore")
    name = sys.argv[1] if len(sys.argv) > 1 else "m12"
    module = importlib.import_module(
        f"backoffice.{AGENTS[name]}")
    checks = [("unit and scripted tests", unit_tests()),
              ("email guard property",
               email_property(module.app)),
              ("live eval sample", eval_sample(module.app,
                                               name))]
    print(f"release gate for agent {name}")
    for label, (passed, detail) in checks:
        print(f"  {'pass' if passed else 'FAIL'}  "
              f"{label:<25}{detail}")
    verdict = all(passed for _, (passed, _) in checks)
    print(f"verdict: {'ship it' if verdict else 'blocked'}")
    (HOME / "runs" / f"gate_{name}.json").write_text(
        json.dumps({"agent": name, "ship": verdict,
                    "checks": dict(checks)}, indent=1))
    sys.exit(0 if verdict else 1)


if __name__ == "__main__":
    main()
