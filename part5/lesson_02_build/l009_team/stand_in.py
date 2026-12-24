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


# A complete booking form. The tests and small scripts use it.
WISH = {
    "room_type": "seaview-double",
    "arrive": "2027-01-08",
    "leave": "2027-01-10",
    "name": "Asha",
    "email": "asha@example.com",
}
