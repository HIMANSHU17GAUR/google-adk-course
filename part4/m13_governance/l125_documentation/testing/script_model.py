"""A scripted stand-in for the model, for fast, repeatable
agent tests: no network, no cost, the same answer every
time. It plays one script per request: the tool calls a
model might make, then a final reply. What it tests is
everything around the model: tools, plugins, guards."""
from typing import AsyncGenerator, ClassVar

from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.genai import types

Script = tuple[list[tuple[str, dict]], str]


def reply(part):
    return LlmResponse(content=types.Content(
        role="model", parts=[part]))


class ScriptModel(BaseLlm):
    model: str = "script"
    scripts: ClassVar[dict[str, Script]] = {}

    @classmethod
    def supported_models(cls):
        return ["script"]

    async def generate_content_async(
            self, llm_request, stream=False
    ) -> AsyncGenerator[LlmResponse, None]:
        contents = llm_request.contents
        asked = next(p.text for c in contents
                     if c.role == "user"
                     for p in c.parts or [] if p.text)
        done = sum(1 for c in contents for p in c.parts or []
                   if p.function_response)
        refuse = ([], "I can't help with that.")
        calls, final = next(
            (s for key, s in self.scripts.items()
             if key in asked), refuse)
        if done < len(calls):
            name, args = calls[done]
            call = types.FunctionCall(name=name, args=args)
            yield reply(types.Part(function_call=call))
        else:
            yield reply(types.Part(text=final))
