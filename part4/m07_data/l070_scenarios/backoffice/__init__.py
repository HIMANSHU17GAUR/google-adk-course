import os

os.environ.setdefault("GRPC_VERBOSITY", "ERROR")

from . import agent  # noqa: E402
