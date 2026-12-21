"""Say what you do, do what you say, prove it. Checks every
control in the register: is its code there, and do its
automated tests pass right now? No model.

    python -m governance.evidence
"""
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

HOME = Path(__file__).resolve().parent.parent


def controls():
    text = (HOME / "governance" / "controls.yaml").read_text()
    return yaml.safe_load(text)


def test_results():
    """Run the whole test suite once: test name -> passed?"""
    out = subprocess.run(
        [sys.executable, "-m", "pytest", "tests", "-q", "-rA",
         "-p", "no:cacheprovider"],
        cwd=HOME, capture_output=True, text=True).stdout
    results = {}
    for status, name in re.findall(
            r"^(PASSED|FAILED|ERROR) \S+::(\w+)", out, re.M):
        ok = results.get(name, True) and status == "PASSED"
        results[name] = ok
    return results


def status(control, results):
    missing = [f for f in control["code"]
               if not (HOME / f).exists()]
    if missing:
        return "MISSING", f"no {', '.join(missing)}"
    if not control["tests"]:
        return "built", "no automated test"
    failed = [t for t in control["tests"]
              if not results.get(t)]
    if failed:
        return "FAILING", f"{len(failed)} test(s) fail"
    return "proven", f"{len(control['tests'])} test(s) pass"


def main():
    results = test_results()
    counts = Counter()
    print(f"{'id':<5}{'control':<46}{'mod':<5}status")
    for c in controls():
        state, why = status(c, results)
        counts[state] += 1
        print(f"{c['id']:<5}{c['control'][:44]:<46}"
              f"{c['module']:<5}{state:<8}{why}")
    total = sum(counts.values())
    print(f"\n{total} controls: " + ", ".join(
        f"{n} {s}" for s, n in counts.most_common()))


if __name__ == "__main__":
    main()
