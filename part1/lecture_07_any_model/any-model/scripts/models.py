"""Our own small model class: first the tool, then the form."""

from google.adk.models import LlmCapabilities
from google.adk.models.lite_llm import LiteLlm


class ToolFirst(LiteLlm):
    """Tells ADK: this model cannot do a form and tools in one request."""

    @property
    def capabilities(self) -> LlmCapabilities:
        return LlmCapabilities(output_schema_and_tools=False)


DEEPSEEK = "vertex_ai/deepseek-ai/deepseek-v4.1-flash-maas"
GLM = "vertex_ai/zai-org/glm-5.2-maas"
