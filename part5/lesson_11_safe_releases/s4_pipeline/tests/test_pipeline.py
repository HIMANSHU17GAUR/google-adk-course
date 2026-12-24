"""The two pipeline files must keep our rules."""

from pathlib import Path

import check_yaml
import pytest
import yaml

HERE = Path(check_yaml.__file__).parent


@pytest.mark.parametrize(
    "path", [check_yaml.CLOUD, check_yaml.GITHUB]
)
def test_a_new_version_starts_behind_the_gate(path):
    found = check_yaml.check(HERE / path)
    assert all(v for v in found.values() if isinstance(v, bool))


def test_python_reads_the_word_on_as_true():
    """A known trap: in old YAML, `on` means yes."""
    plan = yaml.safe_load((HERE / check_yaml.GITHUB).read_text())
    assert "on" not in plan and True in plan
