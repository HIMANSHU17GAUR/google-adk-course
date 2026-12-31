"""The company login: a good letter comes in, and every other one stays outside."""

import jwt
import pytest
from fastapi.testclient import TestClient

from scripts import company_login
from server import login

KEY = company_login.secret
WEB = TestClient(company_login.app)


@pytest.fixture(autouse=True)
def company(monkeypatch):
    for name, value in {"LOGIN_ISSUER": company_login.ME, "LOGIN_AUDIENCE": "company-desk"}.items():
        monkeypatch.setenv(name, value)

    class Keys:
        def get_signing_key_from_jwt(self, _):
            return jwt.PyJWKSet.from_dict(WEB.get("/keys").json())["k1"]

    monkeypatch.setattr(login, "keys", Keys)


def letter(**what):
    return WEB.get("/letter", params=what).json()


def test_a_good_letter():
    assert login.read(letter(name="grace"))["email"] == "grace@bluebasket.example"


@pytest.mark.parametrize("what", [{"seconds": -120}, {"audience": "canteen"}])
def test_too_old_or_for_somebody_else(what):
    with pytest.raises(jwt.InvalidTokenError):
        login.read(letter(**what))


def test_the_name_was_changed():
    head, _, sign = letter(name="grace").split(".")
    words = letter(name="omar").split(".")[1]
    with pytest.raises(jwt.InvalidSignatureError):
        login.read(f"{head}.{words}.{sign}")


def test_a_letter_without_a_signature():
    fake = jwt.encode({"email": "grace@bluebasket.example", "aud": "company-desk"}, "", algorithm="none")
    with pytest.raises(jwt.InvalidTokenError):
        login.read(fake)
