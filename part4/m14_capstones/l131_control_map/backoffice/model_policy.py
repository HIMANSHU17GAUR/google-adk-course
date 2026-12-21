"""Model governance at run time: only approved models may
answer, and every answer records the model version that
actually produced it. Unapproved models are refused before
any call is made."""
import json
import time
from pathlib import Path

from google.adk.models.llm_response import LlmResponse
from google.adk.plugins.base_plugin import BasePlugin
from google.genai import types

HOME = Path(__file__).resolve().parent.parent
APPROVED = {"gemini-3.5-flash"}            # model ids, exact
LOG = HOME / "runs" / "models.jsonl"


class ModelPolicy(BasePlugin):
    def __init__(self, approved=APPROVED, log=LOG):
        super().__init__(name="model_policy")
        self.approved, self.log = set(approved), Path(log)

    def record(self, ctx, **fields):
        self.log.parent.mkdir(exist_ok=True)
        row = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"),
               "agent": ctx.agent_name, **fields}
        with self.log.open("a") as f:
            f.write(json.dumps(row) + "\n")

    async def before_model_callback(self, *, callback_context,
                                    llm_request):
        model = llm_request.model or "unknown"
        if model in self.approved:
            return None
        self.record(callback_context, asked=model,
                    decision="refused")
        return LlmResponse(content=types.Content(
            role="model", parts=[types.Part(
                text=f"blocked: model {model} is not approved"
                " for this agent.")]))

    async def after_model_callback(self, *, callback_context,
                                   llm_response):
        if llm_response.partial:
            return None
        self.record(callback_context, decision="answered",
                    version=llm_response.model_version)
        return None
