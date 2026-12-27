"""The model sends something wrong. What does ADK do? We play the model ourselves."""

import asyncio
from typing import Literal

from google.adk.features import FeatureName, override_feature_enabled
from google.adk.tools import FunctionTool


def add_to_cart(item: str, size: Literal["S", "M", "L"], pieces: int = 1) -> dict:
    """Puts an item into the shopping cart."""
    return {"in_cart": f"{pieces} x {item} {size}", "type_of_pieces": type(pieces).__name__}


CALLS = [
    {"item": "rain jacket", "size": "M", "pieces": 2},
    {"item": "rain jacket"},
    {"item": "rain jacket", "size": "M", "pieces": "2"},
    {"item": "rain jacket", "size": "huge", "pieces": "a few"},
    {"item": "rain jacket", "size": "M", "color": "blue"},
]


async def main():
    tool = FunctionTool(add_to_cart)
    for check in (False, True):
        override_feature_enabled(FeatureName.FUNCTION_TOOL_ARG_VALIDATION, check)
        print("----- check the inputs:", "ON" if check else "OFF, that is the default")
        for args in CALLS:
            result = await tool.run_async(args=args, tool_context=None)
            print(args, "\n    ->", " ".join(str(result).split())[:100])


asyncio.run(main())
