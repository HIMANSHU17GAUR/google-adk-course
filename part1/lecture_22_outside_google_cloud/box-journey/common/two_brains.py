"""Two brains: Gemini, as long as there is a line. The small model in the house, if there is none."""

import asyncio
import time

from google.adk.models import BaseLlm, Gemini

from common.models import house

PAUSE = 30  # seconds: after an error, we don't knock at the closed door each time


class TwoBrains(BaseLlm):
    model: str = "two-brains"
    wait: float = 6  # seconds until the first word
    _big: BaseLlm = None
    _small: BaseLlm = None
    _closed_until: float = 0

    def model_post_init(self, _):
        self._big, self._small = Gemini(model="gemini-3.5-flash-lite"), house()

    async def generate_content_async(self, llm_request, stream=False):
        if time.monotonic() > self._closed_until:
            try:
                llm_request.model = self._big.model
                answer = self._big.generate_content_async(llm_request.model_copy(deep=True), stream)
                first = await asyncio.wait_for(anext(answer), self.wait)
                print("   (Gemini)", flush=True)
                yield first
                async for part in answer:
                    yield part
                return
            except (OSError, TimeoutError, ConnectionError) as e:
                self._closed_until = time.monotonic() + PAUSE
                print(f"   (no line: {type(e).__name__}. I ask the small model in the house)", flush=True)
            except Exception as e:
                if "connect" not in type(e).__name__.lower() and "transport" not in type(e).__name__.lower():
                    raise  # a wrong question stays wrong, also for the small model
                self._closed_until = time.monotonic() + PAUSE
                print(f"   (no line: {type(e).__name__}. I ask the small model in the house)", flush=True)
        llm_request.model = self._small.model
        async for part in self._small.generate_content_async(llm_request, stream):
            yield part
