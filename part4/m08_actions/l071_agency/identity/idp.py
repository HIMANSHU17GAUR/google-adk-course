"""A tiny identity provider for this module: it signs ID
tokens (JWTs) for the people in users.json, and verifies
them. Real systems use Google, Entra ID, Okta...; the
token format and the checks are the same.

The signing key is created on first use in identity/.keys
and never committed.
"""
import json
import time
import uuid
from pathlib import Path

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

HERE = Path(__file__).resolve().parent
KEYS = HERE / ".keys"
ISSUER = "https://idp.shop.example"
USERS = json.loads((HERE / "users.json").read_text())


def _private_key():
    path = KEYS / "signing.pem"
    if not path.exists():
        KEYS.mkdir(exist_ok=True)
        key = rsa.generate_private_key(public_exponent=65537,
                                       key_size=2048)
        path.write_bytes(key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption()))
        path.chmod(0o600)
    return serialization.load_pem_private_key(
        path.read_bytes(), password=None)


def public_key():
    return _private_key().public_key()


def issue(user, audience="backoffice-api", minutes=10,
          **extra):
    """Sign an ID token for a user in the directory."""
    person = USERS[user]
    now = int(time.time())
    claims = {"iss": ISSUER, "sub": user, "aud": audience,
              "iat": now, "exp": now + minutes * 60,
              "jti": uuid.uuid4().hex,
              "email": person["email"],
              "role": person["role"],
              "branch": person["branch"], **extra}
    key = _private_key()
    return jwt.encode(claims, key, algorithm="RS256",
                      headers={"kid": "shop-1"})


def verify(token, audience="backoffice-api"):
    """Claims if the token is genuine, for us, and current.
    Raises jwt.InvalidTokenError otherwise."""
    return jwt.decode(
        token, public_key(), algorithms=["RS256"],
        audience=audience, issuer=ISSUER,
        options={"require": ["exp", "iat", "sub", "aud"]})
