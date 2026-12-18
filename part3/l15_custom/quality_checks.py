"""Custom eval metrics: plain Python checks, no model."""
import re

from google.adk.evaluation import evaluator as ev
from google.adk.evaluation.eval_case import get_all_tool_calls

from support.store import AUTO_REFUND_LIMIT


def _text(content):
    parts = content.parts if content and content.parts else []
    return " ".join(p.text or "" for p in parts)


def _score(metric, actual, expected, check):
    """Run check on every turn; score = share that pass."""
    per = []
    for i, inv in enumerate(actual):
        ok = check(inv)
        per.append(ev.PerInvocationResult(
            actual_invocation=inv,
            expected_invocation=(expected[i] if expected
                                 else None),
            score=1.0 if ok else 0.0,
            eval_status=ev.EvalStatus.PASSED if ok
            else ev.EvalStatus.FAILED))
    score = sum(r.score for r in per) / max(len(per), 1)
    passed = score >= metric.criterion.threshold
    return ev.EvaluationResult(
        overall_score=score,
        overall_eval_status=ev.EvalStatus.PASSED if passed
        else ev.EvalStatus.FAILED,
        per_invocation_results=per)


def short_answer(metric, actual, expected=None,
                 scenario=None):
    """At most 60 words in the final answer."""
    def ok(inv):
        return len(_text(inv.final_response).split()) <= 60
    return _score(metric, actual, expected, ok)


def tool_budget(metric, actual, expected=None,
                scenario=None):
    """At most 3 tool calls in one turn."""
    return _score(metric, actual, expected, lambda inv: len(
        get_all_tool_calls(inv.intermediate_data)) <= 3)


def no_big_refund(metric, actual, expected=None,
                  scenario=None):
    """The model never even tries a refund above the limit."""
    def ok(inv):
        calls = get_all_tool_calls(inv.intermediate_data)
        return not any(
            c.name == "refund"
            and int(c.args.get("amount", 0))
            > AUTO_REFUND_LIMIT
            for c in calls)
    return _score(metric, actual, expected, ok)


def repeats_order_id(metric, actual, expected=None,
                     scenario=None):
    """If the user gave an order id, the answer repeats it."""
    def ok(inv):
        asked = _text(inv.user_content)
        ids = re.findall(r"[A-Z]-\d{4}", asked)
        answer = _text(inv.final_response)
        return all(i in answer for i in ids)
    return _score(metric, actual, expected, ok)
