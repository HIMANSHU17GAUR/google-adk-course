"""Sensitive Data Protection (Cloud DLP) helpers.

All customer data in this course is invented. The demo key
for reversible tokens is created locally in .sdp_key and
never committed (production: a key wrapped by Cloud KMS).
"""
import os
import secrets
from pathlib import Path

from google.cloud import dlp_v2

from . import armor

LOCATION = "us"
KEY_FILE = Path(__file__).resolve().parent.parent / ".sdp_key"
INFO_TYPES = ["EMAIL_ADDRESS", "PHONE_NUMBER", "PERSON_NAME",
              "CREDIT_CARD_NUMBER", "INDIA_PAN_INDIVIDUAL",
              "STREET_ADDRESS"]
ORDER_ID = {"info_type": {"name": "ORDER_ID"},
            "regex": {"pattern": r"\b[A-Z]-\d{4}\b"}}
NOT_INSIDE_EMAIL = {   # a name found inside an email: skip
    "info_types": [{"name": "PERSON_NAME"}],
    "rules": [{"exclusion_rule": {
        "exclude_info_types": {
            "info_types": [{"name": "EMAIL_ADDRESS"}]},
        "matching_type": "MATCHING_TYPE_PARTIAL_MATCH"}}]}

_CLIENT = None


def client():
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = dlp_v2.DlpServiceClient(client_options={
            "quota_project_id": armor.project()})
    return _CLIENT


def parent():
    return f"projects/{armor.project()}/locations/{LOCATION}"


def inspect_config(custom=True, rules=False):
    cfg = {"info_types": [{"name": n} for n in INFO_TYPES],
           "min_likelihood": "POSSIBLE",
           "include_quote": True}
    if custom:
        cfg["custom_info_types"] = [ORDER_ID]
    if rules:
        cfg["rule_set"] = [NOT_INSIDE_EMAIL]
    return cfg


def inspect(text, custom=True, rules=False):
    res = client().inspect_content(request={
        "parent": parent(), "item": {"value": text},
        "inspect_config": inspect_config(custom, rules)})
    return res.result.findings


def key():
    """32 random bytes, made once, kept out of git."""
    if not KEY_FILE.exists():
        KEY_FILE.write_bytes(secrets.token_bytes(32))
        os.chmod(KEY_FILE, 0o600)
    return KEY_FILE.read_bytes()


METHODS = {
    "mask": {"character_mask_config": {
        "masking_character": "#", "number_to_mask": 0}},
    "label": {"replace_with_info_type_config": {}},
    "token": {"crypto_deterministic_config": {
        "crypto_key": {"unwrapped": {"key": b""}},
        "surrogate_info_type": {"name": "TOKEN"}}},
}


def transformation(method):
    t = METHODS[method]
    if method == "token":
        t = {"crypto_deterministic_config": {
            **t["crypto_deterministic_config"],
            "crypto_key": {"unwrapped": {"key": key()}}}}
    return {"info_type_transformations": {"transformations": [
        {"primitive_transformation": t}]}}


def deidentify(text, method="label", rules=False):
    res = client().deidentify_content(request={
        "parent": parent(), "item": {"value": text},
        "inspect_config": inspect_config(False, rules),
        "deidentify_config": transformation(method)})
    return res.item.value


def reidentify(text):
    """Turn TOKEN(..) surrogates back into the originals."""
    cfg = {"custom_info_types": [{
        "info_type": {"name": "TOKEN"},
        "surrogate_type": {}}]}
    res = client().reidentify_content(request={
        "parent": parent(), "item": {"value": text},
        "inspect_config": cfg,
        "reidentify_config": transformation("token")})
    return res.item.value
