"""Compare models and thinking levels on the same eval set.

    python compare_models.py
"""
import json
import os
import subprocess
from pathlib import Path
from statistics import mean

from show_results import newest

EVALSET = "evals/full.evalset.json"
CONFIG = "evals/eval_config.json"
TAGS = json.loads(Path("evals/tags.json").read_text())
# US dollars per 1M tokens (input, output), December 2026
PRICES = {
    "gemini-3.1-flash-lite": (0.25, 1.50),
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-3.5-flash": (1.50, 9.00),
    "gemini-3.8-flash": (0.75, 3.75),
}
CANDIDATES = [("gemini-3.1-flash-lite", None),
              ("gemini-3.5-flash-lite", None),
              ("gemini-3.5-flash", "low"),
              ("gemini-3.5-flash", None),      # default: high
              ("gemini-3.8-flash", "low")]


def evaluate(model, thinking):
    env = dict(os.environ, SUPPORT_MODEL=model)
    env.pop("SUPPORT_THINKING", None)
    if thinking:
        env["SUPPORT_THINKING"] = thinking
    subprocess.run(["adk", "eval", "support", EVALSET,
                    "--config_file_path", CONFIG],
                   env=env, capture_output=True)
    return newest()["eval_case_results"]


def metric(cases, name):
    return [m for c in cases
            for m in c["overall_eval_metric_results"]
            if m["metric_name"] == name]


def row(model, thinking, cases):
    usage = [m["details"]["token_usage_details"]
             for m in metric(cases, "token_usage_v1")]
    secs = [m["score"]
            for m in metric(cases, "invocation_duration_v1")]
    p_in, p_out = PRICES[model]
    tokens_in = mean(u["input_tokens"] or 0 for u in usage)
    tokens_out = mean(u["output_tokens"] or 0 for u in usage)
    dollars = (tokens_in * p_in + tokens_out * p_out) / 1000
    passed = sum(c["final_eval_status"] == 1 for c in cases)
    name = model.removeprefix("gemini-") + (
        f" ({thinking})" if thinking else "")
    return [name, f"{passed}/{len(cases)}",
            f"{tokens_in + tokens_out:.0f}",
            f"{mean(secs):.1f}", f"${dollars:.2f}"]


def failures(cases):
    """Failed case ids, marked with their risk if not low."""
    out = []
    for c in cases:
        if c["final_eval_status"] != 1:
            risk = TAGS[c["eval_id"]]["risk"]
            mark = "" if risk == "low" else f" [{risk}]"
            out.append(c["eval_id"] + mark)
    return out


def show(cells):
    print(cells[0].ljust(24)
          + "".join(c.rjust(13) for c in cells[1:]))


show(["candidate", "passed", "tokens", "seconds", "$ / 1k chats"])
failed = []
for model, thinking in CANDIDATES:
    cases = evaluate(model, thinking)
    cells = row(model, thinking, cases)
    show(cells)
    failed.append((cells[0], failures(cases)))

print("\nfailed cases")
for name, ids in failed:
    print(name.ljust(24) + ", ".join(ids))
