from google.adk.models import BaseLlm, LlmResponse
from google.genai import types


class StandIn(BaseLlm):
    """Speaks the lines that we wrote before. No network."""
    model: str = "stand-in"
    answers: list

    async def generate_content_async(self, llm_request,
                                     stream=False):
        part = self.answers.pop(0)
        yield LlmResponse(content=types.Content(
            role="model", parts=[part]))
