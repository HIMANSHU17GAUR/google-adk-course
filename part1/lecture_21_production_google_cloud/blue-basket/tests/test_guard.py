"""The door for events: a wrong word has to stay outside."""

import pytest
from fastapi.testclient import TestClient

from scripts import events

LETTER = {"message": {"data": "aGVsbG8=", "messageId": "1"}, "subscription": "every-morning"}


@pytest.mark.parametrize("word", ["", "Bearer wrong"])
def test_a_stranger_stays_outside(word):
    with TestClient(events.app) as web:
        r = web.post("/apps/company_desk/trigger/pubsub", json=LETTER, headers={"authorization": word})
        assert r.status_code == 401
