"""Fast tests without a model: the skills, the scripts, the money, and the locks."""

import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from google.adk.skills import load_skill_from_dir

from agents.expense_desk import claims
from scripts.shell import shell

ROOT = Path(__file__).parents[1]
SKILLS = sorted(path for path in (ROOT / "skills").iterdir() if path.is_dir())


class Tool:
    """A small double for the tool context of ADK."""
    def __init__(self, yes=None):
        self.state, self.actions, self.hint = {"name": "Sam"}, SimpleNamespace(skip_summarization=False), None
        self.tool_confirmation = None if yes is None else SimpleNamespace(confirmed=yes)

    def request_confirmation(self, hint):
        self.hint = hint


def cost(paid, back):
    return {"date": "2027-01-14", "what": "hotel", "paid": paid, "back": back, "rule": "hotels, rule 1"}


@pytest.fixture(autouse=True)
def outbox(tmp_path, monkeypatch):
    monkeypatch.setattr(claims, "SENT", tmp_path)
    return tmp_path


@pytest.mark.parametrize("folder", SKILLS, ids=lambda path: path.name)
def test_each_skill_can_be_loaded_and_its_files_exist(folder):
    skill = load_skill_from_dir(folder)
    for page in (*skill.resources.references, *skill.resources.assets, *skill.resources.scripts):
        assert page in " ".join(file.read_text() for file in folder.rglob("*.md")), f"nobody mentions {page}"


def run(*options):
    script = ROOT / "skills/foreign-money/scripts/to_euro.py"
    return subprocess.run([sys.executable, script, *options], capture_output=True, text=True)


def test_francs():
    assert "19.08 euros" in run("--amount", "18.00", "--currency", "CHF", "--month", "2027-01").stdout


def test_a_missing_rate_names_the_next_step():
    answer = run("--amount", "240", "--currency", "GBP", "--month", "2026-03")
    assert answer.returncode == 1 and "Nora" in answer.stderr


def test_the_sum():
    draft = claims.save_draft("Vienna", [cost(0.1, 0.1), cost(0.2, 0.2)], Tool())
    assert draft["total_back"] == "0.30" and not draft["needs_iris"]


def test_iris_looks_at_the_price_and_not_at_the_money_back():
    assert claims.save_draft("Vienna", [cost(600, 100)], Tool())["needs_iris"]


def test_never_more_than_the_receipt():
    assert "error" in claims.save_draft("Vienna", [cost(100, 150)], Tool())


def test_no_yes_no_claim(outbox):
    tool = Tool()
    claims.save_draft("Vienna", [cost(600, 600)], tool)
    claims.send_claim(tool)
    assert "600.00" in tool.hint and "Iris" in tool.hint and not list(outbox.iterdir())


def test_yes_sends_only_once(outbox):
    tool = Tool()
    claims.save_draft("Vienna", [cost(100, 100)], tool)
    claims.send_claim(tool)
    tool.tool_confirmation = SimpleNamespace(confirmed=True)
    assert claims.send_claim(tool)["status"] == "sent"
    assert "already" in claims.send_claim(tool)["error"] and len(list(outbox.iterdir())) == 1


def test_a_changed_draft_needs_a_new_yes(outbox):
    tool = Tool()
    claims.save_draft("Vienna", [cost(100, 100)], tool)
    claims.send_claim(tool)
    claims.save_draft("Vienna", [cost(400, 400)], tool)
    tool.tool_confirmation = SimpleNamespace(confirmed=True)
    assert "changed" in claims.send_claim(tool)["error"] and not list(outbox.iterdir())


@pytest.mark.parametrize("command", ["rm january.csv", "./ls", "curl example.com"])
async def test_the_shell_knows_its_limits(command):
    answer = await shell.run_async(args={"command": command}, tool_context=Tool(yes=True))
    assert "blocked" in answer["error"]
