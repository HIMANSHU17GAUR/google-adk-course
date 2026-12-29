"""The place where the scripts of our skills run."""

import os

from google.adk.code_executors import ContainerCodeExecutor, UnsafeLocalCodeExecutor


def code_room():
    """Normally a closed box. ROOM=local only for scripts that you have read line by line."""
    if os.environ.get("ROOM") == "local":
        return UnsafeLocalCodeExecutor(timeout_seconds=10)
    return ContainerCodeExecutor(image="python:3.12-slim")
