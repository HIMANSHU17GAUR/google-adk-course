"""A walk around the machine, every morning: python -m scripts.morning
Five questions. If one answer is bad, a person has to look."""

import shutil
import sys
import time
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

import httpx
from cryptography import x509


def desk():
    return httpx.get("http://localhost:8080/health", timeout=5).json()["ok"], "the agent answers"


def disk():
    free = shutil.disk_usage(".").free / 1e9
    return free > 5, f"{free:.0f} GB are free on the disk"


def backup():
    newest = max(Path().glob("chats-*.dump"), key=lambda f: f.stat().st_mtime)
    hours = (time.time() - newest.stat().st_mtime) / 3600
    return (hours < 26 and newest.stat().st_size > 1000, f"the last backup is {hours:.0f} hours old")


def certificate():
    paper = x509.load_pem_x509_certificate(Path("company-ca.pem").read_bytes())
    days = (paper.not_valid_after_utc - datetime.now(UTC)).days
    return days > 14, f"the certificate is good for {days} days"


def clock():
    there = parsedate_to_datetime(httpx.get("https://aiplatform.googleapis.com", timeout=5).headers["date"])
    seconds = abs((datetime.now(UTC) - there).total_seconds())
    return seconds < 30, f"our clock is {seconds:.0f} seconds away from Google's"


bad = 0
for question in (desk, disk, backup, certificate, clock):
    try:
        good, words = question()
    except Exception as e:  # no answer is a bad answer
        good, words = False, f"{question.__name__}: {type(e).__name__}"
    bad += not good
    print("okay" if good else "LOOK", " ", words)
print("a good morning" if not bad else f"{bad} for a person")
sys.exit(bad > 0)
