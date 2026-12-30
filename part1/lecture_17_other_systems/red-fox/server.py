"""Opens the door for other agents: uv run uvicorn server:app --port 8001"""

from dotenv import load_dotenv
from google.adk.a2a.utils.agent_to_a2a import to_a2a

load_dotenv()

from agents.red_fox.agent import root_agent  # noqa: E402  (after .env)

app = to_a2a(root_agent, port=8001)
