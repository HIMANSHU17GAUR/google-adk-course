import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture(autouse=True)
def fresh_ledger(tmp_path, monkeypatch):
    """Every test pays into its own empty ledger."""
    from refund_system import payments
    monkeypatch.setattr(payments, "LEDGER",
                        tmp_path / "ledger.json")
