"""Shows the manifest that ADK writes for GKE.

  python show_manifest.py

Nothing leaves your laptop. ADK calls two programs, gcloud and
kubectl. Here, a stand-in takes their place, and starts nothing.
"""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as Thing
from unittest import mock

from google.adk import __version__
from google.adk.cli import cli_deploy

found = {}


def stand_in(command, **options):
    """Plays gcloud and kubectl. It only reads the new file."""
    if command[0].startswith("kubectl"):
        [file] = [word for word in command if word.endswith(".yaml")]
        found["manifest"] = Path(file).read_text()
    return Thing(stdout="", returncode=0)


if __name__ == "__main__":
    with (
        TemporaryDirectory() as place,
        mock.patch.object(cli_deploy.subprocess, "run", stand_in),
        redirect_stdout(StringIO()),  # without ADK's own messages
    ):
        # The manifest does not depend on the code of the agent.
        # So an empty folder is enough here.
        agent = Path(place) / "staydesk"
        agent.mkdir()
        cli_deploy.to_gke(
            agent_folder=str(agent),
            project="my-project",
            region="us-central1",
            cluster_name="hotel-cluster",
            service_name="staydesk",
            app_name="staydesk",
            temp_folder=str(Path(place) / "build"),
            port=8000,
            trace_to_cloud=False,
            otel_to_cloud=False,
            with_ui=False,
            log_level="info",
            adk_version=__version__,
        )
    print(found["manifest"].strip())
