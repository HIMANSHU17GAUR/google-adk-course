"""The proof: without DATABASE, the server must not start."""

import os
import subprocess
import sys

env = {k: v for k, v in os.environ.items() if k != "DATABASE"} | {"LOGIN": "test"}
start = [sys.executable, "-c", "from server import settings; settings.read()"]
done = subprocess.run(start, env=env, capture_output=True)
sys.exit(0 if done.returncode != 0 and b"DATABASE" in done.stderr else 1)
