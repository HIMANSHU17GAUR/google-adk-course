"""adk web reads this file at the start. Now it knows a new address: notebook://notes.db"""

import sys
from pathlib import Path

from google.adk.cli.service_registry import get_service_registry

sys.path.insert(0, str(Path(__file__).parents[1]))              # so that it finds our own package

from agents.garden_helper.notebook import Notebook  # noqa: E402

get_service_registry().register_memory_service("notebook", lambda uri, **_: Notebook(uri.removeprefix("notebook://")))
