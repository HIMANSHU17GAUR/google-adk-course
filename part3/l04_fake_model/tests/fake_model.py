"""A scripted model: replies from a list, no network."""
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.genai import types
from pydantic import Field


class ScriptedModel(BaseLlm):
    model: str = "scripted"
    replies: list = Field(default_factory=list)
    requests: list = Field(default_factory=list)

    async def generate_content_async(self, llm_request,
                                     stream=False):
        self.requests.append(llm_request)  # what was sent
        yield LlmResponse(content=self.replies.pop(0))


def call(name, **args):
    """A model reply that asks for a tool."""
    fc = types.FunctionCall(name=name, args=args)
    return types.Content(role="model",
                         parts=[types.Part(function_call=fc)])


def say(text):
    """A model reply with plain text."""
    return types.Content(role="model",
                         parts=[types.Part(text=text)])
