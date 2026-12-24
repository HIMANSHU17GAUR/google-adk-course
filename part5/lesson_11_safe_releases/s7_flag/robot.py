"""The stand-in model. It can only use the tools that it gets."""

import logging

from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

logging.getLogger("google_adk").setLevel("ERROR")


class Robot(BaseLlm):
    model: str = "stand-in model"

    async def generate_content_async(self, request, stream=False):
        last = request.contents[-1].parts[-1]
        call, text = None, "Please ask our front desk."
        if last.function_response:
            price = last.function_response.response["rs"]
            text = f"Yes. It costs Rs {price:,}."
        elif "late_departure" in request.tools_dict:
            text = None
            call = types.FunctionCall(
                name="late_departure", args={"hotel": "seaview"}
            )
        part = types.Part(text=text, function_call=call)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )
