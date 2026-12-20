"""Cloud KMS, live: envelope encryption of a user's token,
key rotation, and crypto-shredding by disabling a version.

    python kms_demo.py
"""
import json
import secrets
import sys
import time
from pathlib import Path

from google.api_core import exceptions
from google.cloud import kms

from common import KEY_ID, KEY_RING, LOCATION, hide, masked
from common import project

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backoffice.kms_vault import seal, unseal  # noqa: E402

k = kms.KeyManagementServiceClient()
KEY = (f"projects/{project()}/locations/{LOCATION}/keyRings/"
       f"{KEY_RING}/cryptoKeys/{KEY_ID}")


def ver(name):
    return name.rsplit("/", 1)[1]


def wait():
    print("   (waiting 75 s: KMS applies changes within"
          " about a minute)")
    time.sleep(75)


def try_unseal(label, record):
    try:
        print(f"   {label}: {hide(unseal(KEY, record))}")
    except exceptions.GoogleAPICallError as e:
        print(f"   {label}: refused ({type(e).__name__})")


def stored(record):
    return {key: ver(v) if key == "kms_key_version"
            else f"{len(v)} chars"
            for key, v in record.items()}


def main():
    token = "1//refresh_" + secrets.token_hex(10)
    a = seal(KEY, token)
    print("1. sealed a refresh token:", hide(token))
    print("   stored:", json.dumps(stored(a)))
    try_unseal("unsealed", a)

    new = k.create_crypto_key_version(
        parent=KEY, crypto_key_version={})
    k.update_crypto_key_primary_version(
        name=KEY, crypto_key_version_id=ver(new.name))
    print(f"2. rotated: version {ver(new.name)} is primary")
    wait()
    b = seal(KEY, token)
    print("   new record uses version",
          ver(b["kms_key_version"]))
    try_unseal("old record", a)

    old = a["kms_key_version"]
    k.update_crypto_key_version(
        crypto_key_version={"name": old, "state": "DISABLED"},
        update_mask={"paths": ["state"]})
    print(f"3. disabled version {ver(old)}: crypto-shredding")
    wait()
    try_unseal("old record", a)
    try_unseal("new record", b)

    keep = ver(b["kms_key_version"])
    for v in k.list_crypto_key_versions(parent=KEY):
        if ver(v.name) != keep and v.state.name in (
                "ENABLED", "DISABLED"):
            k.destroy_crypto_key_version(name=v.name)
    print("4. older versions scheduled for destruction")
    print("   key:", masked(KEY))


if __name__ == "__main__":
    try:
        main()
    except exceptions.GoogleAPICallError as e:
        print("refused:", masked(e.message.split("[")[0]))
