"""A time limit for any model. No model call may hang for ever."""

import asyncio

from google.adk.models import BaseLlm


class InTime(BaseLlm):
    """Asks the inner model. Each piece must come in time.

    Too slow: a TimeoutError. The plugin in care.py catches it.
    """

    model: str = ""
    inner: BaseLlm
    seconds: float = 8

    def model_post_init(self, _):
        self.model = self.inner.model

    @property
    def capabilities(self):
        return self.inner.capabilities

    async def generate_content_async(self, request, stream=False):
        ask = self.inner.generate_content_async
        pieces = ask(request, stream)
        while True:
            try:
                piece = await asyncio.wait_for(
                    anext(pieces), self.seconds
                )
            except StopAsyncIteration:
                return
            yield piece
