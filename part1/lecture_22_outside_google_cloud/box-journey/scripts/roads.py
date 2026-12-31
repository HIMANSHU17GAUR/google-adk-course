"""Which roads are open from here? python -m scripts.roads [ADDRESS ...]"""

import os
import sys
import time

import httpx

HOSTS = sys.argv[1:] or ["aiplatform.googleapis.com", "sts.googleapis.com", "example.com"]
GATE = os.getenv("HTTPS_PROXY")


def drive(host, **way):
    try:
        with httpx.Client(timeout=5, trust_env=False, **way) as web:
            web.get(f"https://{host}")  # the first one opens the line
            start = time.time()
            web.get(f"https://{host}")
        return f"open, {1000 * (time.time() - start):.0f} ms"
    except httpx.HTTPError as e:
        return f"closed ({str(e)[:32] or type(e).__name__})"


print(f"{'address':<40}{'straight ahead':<44}{'through the gate' if GATE else ''}")
for host in HOSTS:
    print(f"{host:<40}{drive(host):<44}{drive(host, proxy=GATE) if GATE else ''}")
