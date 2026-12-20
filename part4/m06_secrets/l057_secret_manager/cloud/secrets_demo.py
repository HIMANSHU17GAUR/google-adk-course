"""Secret Manager, live: versions, rotation, pinning,
disabling and a cached loader. One demo secret, made if
missing. Values are fake and printed masked.

    python secrets_demo.py
"""
import secrets
import sys
import time
from pathlib import Path

from google.api_core import exceptions
from google.cloud import secretmanager

from common import LABELS, SECRET_ID, hide, masked, project

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backoffice.secrets import get_secret  # noqa: E402

sm = secretmanager.SecretManagerServiceClient()
NAME = f"projects/{project()}/secrets/{SECRET_ID}"


def ensure_secret():
    try:
        sm.get_secret(name=NAME)
    except exceptions.NotFound:
        sm.create_secret(
            parent=f"projects/{project()}",
            secret_id=SECRET_ID,
            secret={"replication": {"automatic": {}},
                    "labels": LABELS})


def versions():
    return sorted(sm.list_secret_versions(parent=NAME),
                  key=lambda v: int(num(v.name)))


def num(name):
    return name.rsplit("/", 1)[1]


def read(version):
    try:
        r = sm.access_secret_version(
            name=f"{NAME}/versions/{version}")
        return hide(r.payload.data.decode())
    except exceptions.FailedPrecondition as e:
        state = e.message.rsplit(" is ", 1)[-1]
        return masked(f"refused: the version is {state}")


def main():
    ensure_secret()
    print("secret:", masked(NAME))
    old = num(versions()[-1].name) if versions() else None
    value = "kp_test_" + secrets.token_hex(12)
    new = sm.add_secret_version(
        parent=NAME, payload={"data": value.encode()})
    print(f"1. rotate: added version {num(new.name)}"
          f" = {hide(value)}")
    print(f"2. latest      -> {read('latest')}")
    if old:
        print(f"   pinned {old:<6} -> {read(old)}")
        sm.disable_secret_version(
            name=f"{NAME}/versions/{old}")
        print(f"3. disabled version {old}")
        print(f"   pinned {old:<6} -> {read(old)}")
    for v in versions()[:-2]:                # keep two
        if v.state.name != "DESTROYED":
            sm.destroy_secret_version(name=v.name)
    print("4. versions now:")
    for v in versions()[-3:]:
        print(f"   {num(v.name):>3}  {v.state.name}")
    for attempt in ("first read", "second read"):
        t = time.perf_counter()
        get_secret(NAME)
        ms = (time.perf_counter() - t) * 1000
        print(f"5. cached loader, {attempt}: {ms:.0f} ms")


if __name__ == "__main__":
    main()
