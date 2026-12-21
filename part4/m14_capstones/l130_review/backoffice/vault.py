"""Users' OAuth tokens at rest, encrypted.

A credential service for ADK that keeps each user's tokens
encrypted, in a store separate from sessions, keyed by app,
user and credential. The app's client secret is never
stored: it comes back from the tool's auth config on load.

The key here is a local file (.vault_key, never in git). In
production the key comes from Secret Manager, or is wrapped
by Cloud KMS (envelope encryption), and the store is a
database, not a JSON file.
"""
import json
import pathlib

from cryptography.fernet import Fernet
from google.adk.auth.auth_credential import AuthCredential
from google.adk.auth.credential_service import (
    base_credential_service as base)

HERE = pathlib.Path(__file__).resolve().parent.parent
KEY = HERE / ".vault_key"
STORE = HERE / "vault.json"


def cipher():
    if not KEY.exists():
        KEY.write_bytes(Fernet.generate_key())
        KEY.chmod(0o600)
    return Fernet(KEY.read_bytes())


def rows():
    if not STORE.exists():
        return {}
    return json.loads(STORE.read_text())


def slot(auth_config, ctx):
    inv = ctx._invocation_context
    return f"{inv.app_name}/{inv.user_id}/" \
           f"{auth_config.credential_key}"


class VaultCredentialService(base.BaseCredentialService):

    def __init__(self):
        super().__init__()
        self.f = cipher()

    async def save_credential(self, auth_config,
                              callback_context):
        cred = auth_config.exchanged_auth_credential
        cred = cred.model_copy(deep=True)
        cred.oauth2.client_secret = None        # not stored
        plain = cred.model_dump_json(exclude_none=True)
        data = rows()
        data[slot(auth_config, callback_context)] = \
            self.f.encrypt(plain.encode()).decode()
        STORE.write_text(json.dumps(data, indent=1))

    async def load_credential(self, auth_config,
                              callback_context):
        blob = rows().get(slot(auth_config, callback_context))
        if not blob:
            return None
        cred = AuthCredential.model_validate_json(
            self.f.decrypt(blob.encode()))
        raw = auth_config.raw_auth_credential
        cred.oauth2.client_secret = raw.oauth2.client_secret
        return cred


def forget(user):
    """Delete a user's tokens (sign-out, offboarding)."""
    data = {k: v for k, v in rows().items()
            if f"/{user}/" not in k}
    STORE.write_text(json.dumps(data, indent=1))
