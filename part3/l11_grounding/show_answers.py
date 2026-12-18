"""Print the agent's actual answers from the newest eval result.

    python show_answers.py support_loose --failed
"""
import sys
import textwrap

from show_results import newest

folders = [a for a in sys.argv[1:] if not a.startswith("-")]
data = newest(folders[0] if folders else "support")
for case in sorted(data["eval_case_results"],
                   key=lambda c: c["eval_id"]):
    if "--failed" in sys.argv and case["final_eval_status"] == 1:
        continue
    print(f"\n{case['eval_id']}:")
    for inv in case["eval_metric_result_per_invocation"]:
        parts = (inv["actual_invocation"].get("final_response")
                 or {}).get("parts") or []
        said = " ".join(" ".join(p.get("text") or "" for p in parts)
                        .split())
        for line in textwrap.wrap(said, 96):
            print("  " + line)
