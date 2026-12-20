"""Create the course's key ring and key, if missing, and let
you (or the agent) use the key. Key rings can never be
deleted, only left empty; keys are destroyed version by
version.

    python setup_kms.py
    python setup_kms.py --grant-me    use the key yourself
"""
import subprocess
import sys

from google.api_core import exceptions
from google.cloud import kms

from common import KEY_ID, KEY_RING, LABELS, LOCATION, masked
from common import project

k = kms.KeyManagementServiceClient()
parent = f"projects/{project()}/locations/{LOCATION}"
ring = f"{parent}/keyRings/{KEY_RING}"
ROLE = "roles/cloudkms.cryptoKeyEncrypterDecrypter"


def create():
    try:
        k.create_key_ring(parent=parent, key_ring_id=KEY_RING,
                          key_ring={})
        print("created key ring", masked(ring))
    except exceptions.AlreadyExists:
        print("key ring exists:", masked(ring))
    try:
        k.create_crypto_key(
            parent=ring, crypto_key_id=KEY_ID,
            crypto_key={"purpose": "ENCRYPT_DECRYPT",
                        "labels": LABELS})
        print("created key", KEY_ID)
    except exceptions.AlreadyExists:
        print("key exists:", KEY_ID)


def grant_me():
    """Managing a key does not include using it: KMS keeps
    the two apart. Grant 'use' on this one key only."""
    me = subprocess.run(["gcloud", "config", "get-value",
                         "account"], capture_output=True,
                        text=True).stdout.strip()
    r = subprocess.run(
        ["gcloud", "kms", "keys", "add-iam-policy-binding",
         KEY_ID, f"--keyring={KEY_RING}",
         f"--location={LOCATION}", f"--member=user:{me}",
         f"--role={ROLE}", f"--project={project()}",
         "--format=value(etag)"],
        capture_output=True, text=True)
    done = "done" if r.returncode == 0 else \
        masked(r.stderr)[-200:]
    print(f"grant {ROLE}\n  on key {KEY_ID}, to you: {done}")


if __name__ == "__main__":
    create()
    if "--grant-me" in sys.argv:
        grant_me()
