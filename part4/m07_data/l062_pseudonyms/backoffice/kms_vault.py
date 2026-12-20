"""Envelope encryption with Cloud KMS. Each record gets its
own data key (DEK). KMS wraps the DEK with our key (KEK),
which never leaves KMS. We store the ciphertext and the
wrapped DEK, never the DEK itself."""
import base64
import os

from cryptography.hazmat.primitives.ciphers import aead
from google.cloud import kms

_kms = None


def client():
    global _kms
    _kms = _kms or kms.KeyManagementServiceClient()
    return _kms


def b64(data):
    return base64.b64encode(data).decode()


def seal(key_name, plain):
    """Encrypt locally with a new DEK; KMS wraps the DEK."""
    dek = aead.AESGCM.generate_key(256)
    nonce = os.urandom(12)
    box = aead.AESGCM(dek)
    data = box.encrypt(nonce, plain.encode(), None)
    wrapped = client().encrypt(name=key_name, plaintext=dek)
    return {"kms_key_version": wrapped.name,
            "wrapped_dek": b64(wrapped.ciphertext),
            "nonce": b64(nonce), "ciphertext": b64(data)}


def unseal(key_name, record):
    """KMS unwraps the DEK; we decrypt locally."""
    dek = client().decrypt(
        name=key_name,
        ciphertext=base64.b64decode(record["wrapped_dek"]))
    nonce = base64.b64decode(record["nonce"])
    data = base64.b64decode(record["ciphertext"])
    box = aead.AESGCM(dek.plaintext)
    return box.decrypt(nonce, data, None).decode()
