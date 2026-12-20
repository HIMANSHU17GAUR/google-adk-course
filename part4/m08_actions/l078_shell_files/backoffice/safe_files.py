"""A file tool that stays inside one folder: the path is
resolved first (symlinks and ../ included), then checked."""
from pathlib import Path

from . import store

WORKSPACE = store.LESSON / "runs" / "workspace"
SECRET_NAMES = (".env", ".key", ".pem", "id_rsa")
MAX_BYTES = 100_000


def inside(path):
    """The real path, if it is inside the workspace."""
    root = WORKSPACE.resolve()
    real = (root / path).resolve()
    if real == root or root in real.parents:
        return real
    return None


def read_file(path: str) -> dict:
    """Read a text file from the shared workspace folder."""
    real = inside(path)
    if real is None:
        return {"blocked": "outside the workspace"}
    if real.name.endswith(SECRET_NAMES):
        return {"blocked": "secret files are not readable"}
    if not real.is_file():
        return {"error": f"no file {path}"}
    if real.stat().st_size > MAX_BYTES:
        return {"blocked": "file is too large"}
    return {"path": path, "text": real.read_text("utf-8",
                                                 "replace")}
