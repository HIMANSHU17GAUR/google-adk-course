"""Run the same eval set with four ways of matching tool calls.

    python try_match_types.py
"""
import json
import subprocess
from pathlib import Path

MODES = ["exact", "in_order", "any_order", "no_args"]
EVALSET = "evals/trajectory.evalset.json"


def newest():
    files = Path("support/.adk/eval_history").glob("*.json")
    path = max(files, key=lambda p: p.stat().st_mtime)
    data = json.loads(path.read_text())
    return json.loads(data) if isinstance(data, str) else data


table = {}
for mode in MODES:
    subprocess.run(["adk", "eval", "support", EVALSET,
                    "--config_file_path", f"evals/{mode}.json"],
                   capture_output=True)
    for case in newest()["eval_case_results"]:
        ok = case["final_eval_status"] == 1
        table.setdefault(case["eval_id"], {})[mode] = (
            "pass" if ok else "FAIL")

print("case".ljust(18) + "".join(m.rjust(11) for m in MODES))
for eid in sorted(table):
    print(eid.ljust(18) + "".join(
        table[eid][m].rjust(11) for m in MODES))
