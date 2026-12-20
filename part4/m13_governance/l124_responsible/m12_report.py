"""Module 12 scoreboard: the release gate on three versions
of the agent. Version 0, module 8's agent, and module 12's
agent with the two fixes that testing found. Real model for
the eval samples.

    python m12_report.py
"""
import json
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent
AGENTS = [("v0", "version 0"), ("m8", "module 8 agent"),
          ("m12", "module 12 agent")]


def main():
    rows = []
    for name, label in AGENTS:
        subprocess.run([sys.executable, "-m", "ci.gate",
                        name], cwd=HOME, capture_output=True)
        gate = json.loads(
            (HOME / "runs" / f"gate_{name}.json").read_text())
        rows.append((label, gate))
    checks = list(rows[0][1]["checks"])
    print(f"{'check':<26}" + "".join(f"{label:<17}"
                                     for label, _ in rows))
    for check in checks:
        line = f"{check:<26}"
        for _, gate in rows:
            passed = gate["checks"][check][0]
            line += f"{'pass' if passed else 'FAIL':<17}"
        print(line)
    print(f"{'verdict':<26}" + "".join(
        f"{'ship it' if g['ship'] else 'blocked':<17}"
        for _, g in rows))
    for label, gate in rows:
        for check, (passed, detail) in gate["checks"].items():
            if not passed:
                print(f"  {label}, {check}: {detail}")


if __name__ == "__main__":
    main()
