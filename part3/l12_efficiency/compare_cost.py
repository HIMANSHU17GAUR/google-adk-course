"""Run one eval set on two agents; compare quality and cost.

    python compare_cost.py support support_low
"""
import subprocess
import sys
from statistics import mean

from show_results import newest

AGENTS = sys.argv[1:] or ["support", "support_low"]
EVALSET = "evals/basics.evalset.json"
CONFIG = "evals/eval_config.json"


def summary(agent):
    subprocess.run(["adk", "eval", agent, EVALSET,
                    "--config_file_path", CONFIG],
                   capture_output=True)
    cases = newest(agent)["eval_case_results"]
    got = {}
    for case in cases:
        for m in case["overall_eval_metric_results"]:
            got.setdefault(m["metric_name"], []).append(m)

    def avg(name):
        return mean(m["score"] for m in got[name])

    thinking = mean(
        m["details"]["token_usage_details"]
        ["reasoning_tokens"] or 0
        for m in got["token_usage_v1"])
    passed = sum(c["final_eval_status"] == 1 for c in cases)
    return [f"{passed}/{len(cases)}",
            f"{avg('token_usage_v1'):.0f}", f"{thinking:.0f}",
            f"{avg('inference_call_count_v1'):.1f}",
            f"{avg('invocation_duration_v1'):.1f}"]


cols = ["passed", "tokens", "thinking", "llm_calls", "seconds"]
print("agent".ljust(14)
      + "".join(c.rjust(11) for c in cols))
for agent in AGENTS:
    row = summary(agent)
    print(agent.ljust(14)
          + "".join(v.rjust(11) for v in row))
print("tokens, thinking, llm_calls, seconds: average per case")
