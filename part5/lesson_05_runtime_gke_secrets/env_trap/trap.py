"""A trap on the way to Agent Runtime: the file .env wins.

  python trap.py

ADK packs the small agent `desk` two times. The first time, a file
.env is in its folder. The second time, it is one folder up.
A stand-in plays Google Cloud, so nothing leaves your laptop.
"""

import json
import shutil
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as Thing

from google.adk.cli import cli_deploy
from google.adk.dependencies import _agentplatform

DESK = Path(__file__).resolve().parent / "desk"
LIST = json.loads((DESK / ".agent_engine_config.json").read_text())
HOME = "projects/my-project/locations/us-central1/"
HOME += "reasoningEngines/1234567890"
sent = {}


class StandIn:
    """Answers like Agent Runtime, but it only takes notes."""

    def __init__(self, **settings):
        self.runtimes = self

    def list(self, **which):
        return []  # there is no agent with this name yet

    def create(self, **settings):
        return Thing(api_resource=Thing(name=HOME))

    def update(self, name, config):
        sent.update(config)


def deploy(folder):
    """ADK packs the folder. We show its lines about settings."""
    lines = StringIO()
    with redirect_stdout(lines):
        cli_deploy.to_agent_engine(
            agent_folder=str(folder),
            project="my-project",
            region="us-central1",
        )
    for line in lines.getvalue().splitlines():
        if line.startswith(("Reading agent", "Reading env", "Over")):
            print(line.replace(str(folder), "..."))
    print("What really goes to the cloud:")
    print(dict(sent["env_vars"]))


if __name__ == "__main__":
    _agentplatform.agentplatform = Thing(Client=StandIn)
    print("In my list:", ", ".join(LIST["env_vars"]))
    with TemporaryDirectory() as place:
        folder = Path(place).resolve() / "desk"
        shutil.copytree(DESK, folder)

        print("\n--- .env is in the folder of the agent")
        settings = folder / ".env"
        settings.write_text("GOOGLE_CLOUD_LOCATION=global\n")
        deploy(folder)

        print("\n--- .env is one folder up")
        settings.rename(folder.parent / ".env")
        deploy(folder)
