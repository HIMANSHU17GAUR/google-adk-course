"""One question with one right answer. 0 = good, 1 = bad.

python check_price.py
"""

import os
import sys
import tempfile

os.environ["STAYDESK_DB"] = tempfile.mkdtemp() + "/hotel.db"
# A price needs no model. This is a wall: nobody listens there.
os.environ["GOOGLE_API_KEY"] = "not-a-key"
os.environ["GOOGLE_GEMINI_BASE_URL"] = "http://127.0.0.1:9"

from staydesk.agent import check_rooms  # noqa: E402

stay = check_rooms("garden-double", "2027-01-08", "2027-01-10")
right = stay["total_rs"] == 2 * 4200
print("two nights:", stay["total_rs"], "ok" if right else "WRONG")
sys.exit(0 if right else 1)
