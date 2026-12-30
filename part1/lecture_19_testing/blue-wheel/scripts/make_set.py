"""Makes a test set for ADK out of our table: python -m scripts.make_set questions"""

import ast
import sys
from pathlib import Path

from google.adk.evaluation.eval_case import EvalCase, IntermediateData, Invocation, SessionInput
from google.adk.evaluation.eval_set import EvalSet
from google.genai import types

EVALS = Path(__file__).parents[1] / "evals"


def read_calls(text: str) -> list[types.FunctionCall]:
    """price(bike="e-bike", days=4) is a tool with its values. A minus is no tool."""
    if text == "-":
        return []
    return [
        types.FunctionCall(
            name=call.func.id,
            args={value.arg: ast.literal_eval(value.value) for value in call.keywords},
        )
        for call in ast.parse(f"[{text}]", mode="eval").body.elts
    ]


def read_table(name: str) -> list[tuple[str, str, list, str]]:
    lines = (EVALS / f"{name}.txt").read_text().splitlines()
    rows = [line.split(" | ") for line in lines if line and not line.startswith("#")]
    return [(id, question, read_calls(tools), good) for id, question, tools, good in rows]


def one_case(id: str, question: str, calls: list, good: str) -> EvalCase:
    turn = Invocation(
        user_content=types.UserContent(question),
        final_response=types.ModelContent(good),
        intermediate_data=IntermediateData(tool_uses=calls),
    )
    desk = SessionInput(app_name="bike_desk", user_id="customer")
    return EvalCase(eval_id=id, conversation=[turn], session_input=desk)


if __name__ == "__main__":
    name = sys.argv[1]
    cases = [one_case(*row) for row in read_table(name)]
    file = EVALS / f"{name}.evalset.json"
    file.write_text(
        EvalSet(eval_set_id=name, eval_cases=cases).model_dump_json(
            indent=2, exclude_none=True
        )
    )
    print(f"{len(cases)} questions are now in {file.name}")
