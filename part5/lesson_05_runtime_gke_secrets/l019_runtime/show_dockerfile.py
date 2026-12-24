"""Shows the Dockerfile that ADK writes for Agent Runtime.

  python show_dockerfile.py

Nothing leaves your laptop. A stand-in plays Google Cloud, and
the project and the number are made up.
"""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from types import SimpleNamespace as Thing

from google.adk.cli import cli_deploy
from google.adk.dependencies import _agentplatform

AGENT = Path(__file__).resolve().parent / "staydesk"
HOME = "projects/my-project/locations/us-central1/"
HOME += "reasoningEngines/1234567890"
found = {}


class StandIn:
    """Answers like Agent Runtime, but it only looks and notes."""

    def __init__(self, **settings):
        self.runtimes = self

    def list(self, **which):
        return []  # there is no agent with this name yet

    def create(self, **settings):
        return Thing(api_resource=Thing(name=HOME))

    def update(self, name, config):
        found["recipe"] = Path("Dockerfile").read_text()
        found["files"] = sorted(
            path.name for path in Path("agents/staydesk").iterdir()
        )


if __name__ == "__main__":
    _agentplatform.agentplatform = Thing(Client=StandIn)
    with redirect_stdout(StringIO()):  # without ADK's own messages
        cli_deploy.to_agent_engine(
            agent_folder=str(AGENT),
            project="my-project",
            region="us-central1",
            skip_agent_import_validation=False,  # as in deploy.sh
        )
    print(found["recipe"].strip())
    print("\nThese files travel:", ", ".join(found["files"]))
