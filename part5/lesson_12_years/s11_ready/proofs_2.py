"""Money, seeing, and changing. The same rule: do it, look."""

import json
import subprocess
import sys
from importlib.metadata import version

import desk
from proofs_1 import say


def log_lines():
    """The whole log. A machine must be able to read it."""
    lines = desk.LOG.read_text().splitlines()
    try:
        return [json.loads(line) for line in lines]
    except ValueError:
        raise ValueError("the log is not JSON") from None


def call_limit():
    """The stand-in model counts, not the log."""
    guest = desk.new_guest()
    before = guest.get("/robot").json()
    say(guest, "use check_rooms for ever")
    calls = guest.get("/robot").json() - before
    assert calls <= 50, f"a loop: {calls} calls for one message"
    return f"a loop without an end: stopped after {calls} calls"


def tokens():
    guest = desk.new_guest()
    say(guest, "use check_rooms")
    chat = guest.cookies["chat"][:8]
    ours = [x for x in log_lines() if x.get("chat") == chat]
    used = [line["tokens"] for line in ours]
    assert len(used) == 2 and all(used), "no tokens in the log"
    return f"one question: {len(used)} calls, {sum(used)} tokens"


def logs():
    lines, text = log_lines(), desk.LOG.read_text()
    assert all("severity" in line for line in lines)
    assert "Asha" not in text and "asha@" not in text, "a name!"
    return f"all {len(lines)} lines are JSON, no name inside"


def health():
    answer = desk.new_guest().get("/health")
    code = answer.status_code
    assert code == 200, f"/health answers with {code}"
    return "/health answers with 200"


def same_box():
    file = desk.FOLDER / "requirements.lock"
    assert file.exists(), "there is no requirements.lock"
    words = file.read_text().split()
    pins = [word.split("==") for word in words if "==" in word]
    assert all(version(name) == number for name, number in pins)
    return f"{len(pins)} exact versions, the same as here"


def tests_first():
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "tests"],
        cwd=desk.FOLDER,
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, "no tests, or a red one"
    build = (desk.FOLDER / "cloudbuild.yaml").read_text()
    assert build.index("pytest") < build.index("docker\n")
    result = done.stdout.splitlines()[-1].split(" in ")[0]
    return f"{result}, and they are step 1 of the build"
