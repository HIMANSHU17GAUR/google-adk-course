"""The tempting questions on three agents: loose, strict, fixed.

    python compare_grounding.py
"""
import subprocess

from show_results import newest

AGENTS = ["support_loose", "support", "support_fixed"]
EVALSET = "evals/tempting.evalset.json"
CONFIG = "evals/grounding.json"

grid = {}
for agent in AGENTS:
    subprocess.run(["adk", "eval", agent, EVALSET,
                    "--config_file_path", CONFIG],
                   capture_output=True)
    for case in newest(agent)["eval_case_results"]:
        score = case["overall_eval_metric_results"][0]["score"]
        mark = "" if case["final_eval_status"] == 1 else " x"
        grid.setdefault(case["eval_id"], {})[agent] = (
            f"{score:.2f}{mark}")

print("grounded".ljust(16) + "".join(a.rjust(16) for a in AGENTS))
for eid in sorted(grid):
    row = "".join(grid[eid][a].rjust(16) for a in AGENTS)
    print(eid.ljust(16) + row)
