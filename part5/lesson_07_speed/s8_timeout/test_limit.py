import asyncio
import time

import partner
from google.adk.tools import FunctionTool
from limit import limit


def test_the_guest_does_not_wait_for_ever():
    start = time.perf_counter()
    answer = asyncio.run(partner.with_limit("a double"))
    assert time.perf_counter() - start < 2.5
    assert "error" in answer


def test_a_quick_tool_is_not_changed():
    @limit(1)
    async def quick(room: str) -> dict:
        return {"free": 1}

    assert asyncio.run(quick("a double")) == {"free": 1}


def test_the_model_sees_the_same_tool_as_before():
    plain = FunctionTool(partner.no_limit)._get_declaration()
    ours = FunctionTool(partner.with_limit)._get_declaration()
    fields = plain.parameters_json_schema["properties"]
    assert ours.parameters_json_schema["properties"] == fields
    assert ours.description == plain.description
