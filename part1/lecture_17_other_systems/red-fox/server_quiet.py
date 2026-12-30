"""The same door, but a little stricter: uv run uvicorn server_quiet:app --port 8001"""

from dotenv import load_dotenv
from google.adk.a2a.converters.part_converter import convert_genai_part_to_a2a_part
from google.adk.a2a.executor.a2a_agent_executor import A2aAgentExecutor
from google.adk.a2a.executor.config import A2aAgentExecutorConfig
from google.adk.a2a.utils.agent_to_a2a import to_a2a

load_dotenv()

from agents.red_fox.agent import root_agent  # noqa: E402  (after .env)

ASK = "adk_request_confirmation"

def only_words(part):
    """Tool calls and their results stay in our house. Only one question may go out."""
    are_you_sure = part.function_call and part.function_call.name == ASK
    words = part.text and not part.thought
    return convert_genai_part_to_a2a_part(part) if words or are_you_sure else None


app = to_a2a(root_agent, port=8001, agent_executor_factory=lambda runner: A2aAgentExecutor(
    runner=runner, config=A2aAgentExecutorConfig(gen_ai_part_converter=only_words)))
