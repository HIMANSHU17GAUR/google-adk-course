"""Show each rubric's verdict, per case, from the newest eval result.

    python show_rubrics.py              every case
    python show_rubrics.py --failed     only cases with a NO
"""
import sys
import textwrap

from show_results import newest

folders = [a for a in sys.argv[1:] if not a.startswith("-")]
cases = newest(folders[0] if folders else "support")
for case in sorted(cases["eval_case_results"],
                   key=lambda c: c["eval_id"]):
    lines = []
    for inv in case["eval_metric_result_per_invocation"]:
        for m in inv["eval_metric_results"]:
            scores = (m.get("details") or {}).get("rubric_scores")
            for r in scores or []:
                ok = (r.get("score") or 0) >= 1
                why = " ".join((r.get("rationale") or "").split())
                lines.append((ok, f"  {'yes' if ok else 'NO '} "
                              f"{r['rubric_id']:<15}"
                              + textwrap.shorten(why, 70)))
    if "--failed" in sys.argv and all(ok for ok, _ in lines):
        continue
    print(f"\n{case['eval_id']}")
    for _, line in lines:
        print(line)
