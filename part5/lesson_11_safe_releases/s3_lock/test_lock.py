"""Is the lock file complete? This test needs no network."""

import re
from pathlib import Path

LOCK = Path(__file__).with_name("requirements.lock").read_text()
WISHES = Path(__file__).with_name("requirements.in").read_text()
PACKAGES = re.split(r"\n(?=[a-z])", LOCK.split("lock\n", 1)[1])


def test_every_wish_is_in_the_lock():
    for name in WISHES.split():
        assert any(p.startswith(f"{name}==") for p in PACKAGES)


def test_every_package_has_a_version_and_a_hash():
    for package in PACKAGES:
        assert re.match(r"[\w.\-]+==[\d.]+", package)
        assert "--hash=sha256:" in package
