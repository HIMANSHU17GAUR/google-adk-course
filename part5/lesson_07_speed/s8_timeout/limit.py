"""A time limit for any async tool: @limit(2)."""

import asyncio
import functools

LATE = "No answer in time. Offer to ask a person."


def limit(seconds):
    """After so many seconds the model gets an honest error."""

    def around(tool):
        @functools.wraps(tool)  # keeps name, text and types
        async def with_limit(*args, **kwargs):
            try:
                async with asyncio.timeout(seconds):
                    return await tool(*args, **kwargs)
            except TimeoutError:
                return {"error": LATE}

        return with_limit

    return around
