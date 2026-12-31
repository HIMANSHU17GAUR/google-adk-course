"""A practice model. It needs no login and costs nothing: MODEL=practice
It is not clever. It only takes the same way as a real model: helper, tool, answer."""

import asyncio
import os
import re

from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

WAYS = {"payments": "on_call", "order": "orders", "leave": "rules", "hotel": "rules", "invoice": "invoices"}
TOPICS = {"hotel": "travel", "leave": "leave", "payments": "payments"}


class Practice(BaseLlm):
    model: str = "practice"

    async def generate_content_async(self, llm_request, stream=False):
        await asyncio.sleep(float(os.getenv("SECONDS_EACH", "1")))  # a real model needs some time, too
        parts = [p for c in llm_request.contents for p in c.parts or []]
        question = next((p.text for p in reversed(parts) if p.text and "?" in p.text), "").lower()
        last, tools = parts[-1].function_response, [t for t in llm_request.tools_dict if t != "transfer_to_agent"]
        me = re.search(r'internal name is "(\w+)"', str(llm_request.config.system_instruction))
        helper = next((h for w, h in WAYS.items() if w in question), None)
        if last and last.name != "transfer_to_agent":
            part = types.Part(text=f"Practice answer: {last.response}")
        elif tools and helper in (None, me and me.group(1)):
            word = re.search(r"[ar]-\d+", question)
            topic = word.group() if word else next((t for w, t in TOPICS.items() if w in question), "leave")
            name = {"service_health": "service", "read_rule": "topic"}.get(tools[0], "number")
            part = types.Part(function_call=types.FunctionCall(name=tools[0], args={name: topic}))
        else:
            call = types.FunctionCall(name="transfer_to_agent", args={"agent_name": helper})
            part = types.Part(function_call=call) if helper else types.Part(text="Practice answer: no helper fits.")
        tokens = types.GenerateContentResponseUsageMetadata(prompt_token_count=0, candidates_token_count=0)
        yield LlmResponse(content=types.Content(role="model", parts=[part]), usage_metadata=tokens)
