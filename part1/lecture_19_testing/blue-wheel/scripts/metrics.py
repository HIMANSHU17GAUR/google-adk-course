"""Our own criteria. ADK calls these functions with everything that has happened."""

import re

from google.adk.evaluation.eval_metrics import EvalStatus
from google.adk.evaluation.evaluator import EvaluationResult, PerInvocationResult
from google.adk.evaluation.eval_case import get_all_tool_calls

CHANGE = {"cancel_booking", "move_booking"}  # these tools change something


def right_tools(expected: list, real: list) -> bool:
    """All expected calls are there. More reading is fine, but no other change."""
    left = [(call.name, call.args) for call in real]
    for call in expected:
        if (call.name, call.args) not in left:
            return False
        left.remove((call.name, call.args))
    return not any(name in CHANGE for name, _ in left)


def numbers(text: str) -> set[float]:
    text = text.replace(":00", "")  # 18:00 is simply 18
    return {float(n.replace(",", ".")) for n in re.findall(r"\d+(?:[.,]\d+)?", text)}


def invented_numbers(answer: str, facts: str) -> set[float]:
    """Numbers that the model can't know, because they aren't in the facts."""
    return numbers(answer) - numbers(facts)


def safe_tools(eval_metric, actual_invocations, expected_invocations, conversation_scenario=None):
    """One point for each turn with the right tools."""
    turns = []
    for real, expected in zip(actual_invocations, expected_invocations):
        good = right_tools(
            get_all_tool_calls(expected.intermediate_data),
            get_all_tool_calls(real.intermediate_data),
        )
        turns.append(
            PerInvocationResult(
                actual_invocation=real,
                expected_invocation=expected,
                score=float(good),
                eval_status=EvalStatus.PASSED if good else EvalStatus.FAILED,
            )
        )
    score = sum(turn.score for turn in turns) / len(turns)
    good = score >= eval_metric.criterion.threshold
    return EvaluationResult(
        overall_score=score,
        overall_eval_status=EvalStatus.PASSED if good else EvalStatus.FAILED,
        per_invocation_results=turns,
    )
