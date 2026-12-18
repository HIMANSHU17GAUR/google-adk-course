"""The nightly check: judge yesterday's real conversations.

    python nightly.py
No expected answers exist for real traffic, so only
reference-free metrics run: grounding and rubrics.
Flagged conversations become draft eval cases.
"""
import asyncio
import inspect
import json
from pathlib import Path

from google.adk.evaluation.eval_config import (
    EvalConfig, get_eval_metrics_from_config)
from google.adk.evaluation.evaluation_generator import (
    EvaluationGenerator)
from google.adk.evaluation.metric_evaluator_registry import (
    DEFAULT_METRIC_EVALUATOR_REGISTRY as REGISTRY)
from google.adk.sessions.sqlite_session_service import (
    SqliteSessionService)

CONFIG = EvalConfig.model_validate_json(
    Path("evals/nightly.json").read_text())
SHORT = {"hallucinations_v1": "grounded",
         "rubric_based_final_response_quality_v1": "rubrics"}
METRICS = [m for m in get_eval_metrics_from_config(CONFIG)
           if m.metric_name in SHORT]     # skip cost metrics


def load_feedback():
    lines = Path("feedback.jsonl").read_text().splitlines()
    return {f["session_id"]: f["rating"]
            for f in map(json.loads, lines)}


async def judge(invocations):
    scores = {}
    for metric in METRICS:
        evaluator = REGISTRY.get_evaluator(metric)
        result = evaluator.evaluate_invocations(invocations)
        if inspect.isawaitable(result):    # async judges
            result = await result
        name = SHORT[metric.metric_name]
        scores[name] = result.overall_score
    return scores


async def main():
    service = SqliteSessionService("prod_sessions.db")
    listed = await service.list_sessions(app_name="support")
    feedback = load_feedback()
    report, flagged = [], []
    for item in listed.sessions:
        session = await service.get_session(
            app_name="support", user_id=item.user_id,
            session_id=item.id)
        invocations = (EvaluationGenerator
                       .convert_events_to_eval_invocations(
                           session.events))
        scores = await judge(invocations)
        rating = feedback.get(session.id, "-")
        question = invocations[0].user_content.parts[0].text
        bad = (rating == "down"
               or any((s or 0) < 1 for s in scores.values()))
        report.append((question, scores, rating, bad))
        if bad:
            flagged.append((session.id, invocations))
    print_report(report)
    save_drafts(flagged)


def print_report(report):
    print(f"{'question':<46}{'grounded':>9}{'rubrics':>9}"
          f"{'thumbs':>8}")
    for question, scores, rating, bad in report:
        cells = "".join(f"{scores[k] or 0:>9.2f}"
                        for k in ("grounded", "rubrics"))
        mark = "  <- review" if bad else ""
        print(f"{question[:44]:<46}{cells}{rating:>8}{mark}")
    grounded = [s["grounded"] or 0 for _, s, _, _ in report]
    downs = sum(r == "down" for _, _, r, _ in report)
    print(f"\n{len(report)} conversations, grounded "
          f"{sum(grounded) / len(grounded):.2f} on average, "
          f"{downs} thumbs down, "
          f"{sum(b for *_, b in report)} to review")


def save_drafts(flagged):
    """Flagged conversations become draft eval cases."""
    cases = [{"eval_id": f"prod_{sid[:8]}",
              "conversation": [i.model_dump(mode="json",
                                            exclude_none=True)
                               for i in invocations]}
             for sid, invocations in flagged]
    out = Path("evals/from_production.evalset.json")
    out.write_text(json.dumps(
        {"eval_set_id": "from_production",
         "description": "Drafts: write the expected answers",
         "eval_cases": cases}, indent=2))
    print(f"{len(cases)} draft cases -> {out}")


asyncio.run(main())
