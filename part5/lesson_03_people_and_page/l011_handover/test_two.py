"""Two more promises. No model, no cost."""
import pytest
from staydesk.hotel_db import create
from test_handover import play


@pytest.fixture(autouse=True)
def fresh_hotel():
    create("try.db").close()


def test_meera_sees_the_later_messages():
    _, tickets = play("refund, please", "it was Rs 13,000")
    assert "Rs 13,000" in tickets[0]["chat"]


def test_danger_reaches_an_open_ticket():
    _, tickets = play("refund, please", "There is a fire!")
    assert tickets[0]["reason"] == "danger"
