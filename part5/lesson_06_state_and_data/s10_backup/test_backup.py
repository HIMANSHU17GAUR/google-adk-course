"""The most important test of all: can we restore? No model."""

import subprocess

import pytest

from fill import check, fill
from restore_test import FILE, backup, restore


@pytest.fixture(scope="module", autouse=True)
def database_and_backup():
    fill("s10")
    backup()


def test_the_restored_database_is_the_same():
    restore()
    assert check("s10_new") == check("s10")
    assert check("s10_new")["events"][0] == 40000


def test_a_cut_file_is_an_error():
    whole = FILE.read_bytes()
    try:
        FILE.write_bytes(whole[: len(whole) // 2])
        with pytest.raises(subprocess.CalledProcessError):
            restore()
    finally:
        FILE.write_bytes(whole)
