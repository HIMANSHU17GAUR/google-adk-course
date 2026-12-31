"""Do we believe the certificates of our two partners? python -m scripts.trust"""

import os

import httpx

print("I believe the list in:", os.getenv("SSL_CERT_FILE", "the package of Python"))
for name, url in {"the company": "https://localhost:8443", "Google": "https://aiplatform.googleapis.com"}.items():
    try:
        print(f"  {name:<12} yes  (answer {httpx.get(url, timeout=10).status_code})")
    except httpx.ConnectError as e:
        print(f"  {name:<12} NO   {str(e)[:78]}")
