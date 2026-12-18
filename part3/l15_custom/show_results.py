"""Show the newest eval result of an agent as a small table.

    python show_results.py              newest result of ./support
    python show_results.py --no-cost    hide tokens, calls and time
    python show_results.py support_low  another agent folder
"""
import json
import sys
from pathlib import Path

SHORT = {
    "tool_trajectory_avg_score": "tools",
    "tool_parameter_match": "args",
    "response_match_score": "words",
    "final_response_match_v2": "judge",
    "rubric_based_final_response_quality_v1": "rubrics",
    "rubric_based_tool_use_quality_v1": "tool_rubric",
    "hallucinations_v1": "grounded",
    "safety_v1": "safe",
    "rubric_based_multi_turn_trajectory_quality_v1": "multi_turn",
    "per_turn_user_simulator_quality_v1": "simulator",
    "tool_call_count_v1": "tool_calls",
    "inference_call_count_v1": "llm_calls",
    "token_usage_v1": "tokens",
    "invocation_duration_v1": "seconds",
}
COST = {"tool_calls", "llm_calls", "tokens", "seconds"}


def cell(name, m):
    score = m.get("score")
    if score is None:
        return "-"
    if name in ("tokens", "tool_calls", "llm_calls"):
        return f"{score:.0f}"
    if name == "seconds":
        return f"{score:.1f}"
    mark = " x" if m.get("eval_status") == 2 else ""
    return f"{score:.2f}{mark}"


def newest(agent="support"):
    files = Path(agent, ".adk", "eval_history").glob("*.json")
    path = max(files, key=lambda p: p.stat().st_mtime)
    data = json.loads(path.read_text())
    return json.loads(data) if isinstance(data, str) else data


def main():
    folders = [a for a in sys.argv[1:] if not a.startswith("-")]
    data = newest(folders[0] if folders else "support")
    rows, cols = [], []
    for case in sorted(data["eval_case_results"],
                       key=lambda c: (c["eval_id"],
                                      c.get("repetition_index") or 0)):
        row = {}
        for m in case["overall_eval_metric_results"]:
            name = SHORT.get(m["metric_name"], m["metric_name"])
            if "--no-cost" in sys.argv and name in COST:
                continue
            row[name] = cell(name, m)
            if name not in cols:
                cols.append(name)
        ok = "PASS" if case["final_eval_status"] == 1 else "FAIL"
        rows.append((case["eval_id"], ok, row))
    width = max(len(r[0]) for r in rows) + 2
    print("case".ljust(width) + "result  " +
          "".join(c.rjust(max(len(c), 7) + 2) for c in cols))
    for eid, ok, row in rows:
        print(eid.ljust(width) + ok.ljust(8) + "".join(
            row.get(c, "").rjust(max(len(c), 7) + 2) for c in cols))


if __name__ == "__main__":
    main()
