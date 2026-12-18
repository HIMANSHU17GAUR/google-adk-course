"""Print the simulated conversations of the newest result.

    python show_conversation.py
"""
import textwrap

from show_results import newest


def text(content):
    parts = (content or {}).get("parts") or []
    return " ".join((p.get("text") or "") for p in parts)


cases = sorted(newest()["eval_case_results"],
               key=lambda c: c["eval_id"])
for case in cases:
    ok = "PASS" if case["final_eval_status"] == 1 else "FAIL"
    print(f"\n== {case['eval_id']}: {ok}")
    for inv in case["eval_metric_result_per_invocation"]:
        turn = inv["actual_invocation"]
        for who, key in (("customer", "user_content"),
                         ("agent", "final_response")):
            said = " ".join(text(turn.get(key)).split())
            line = textwrap.shorten(said, 92)
            print(f"  {who:>8}: {line}")
