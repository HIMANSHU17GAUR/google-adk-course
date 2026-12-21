"""Where does our agent's data go? A live check of which
Gemini locations answer, and a report of the locations in
our own configuration.

    python residency_check.py
"""
import os
import re
import time

from google import genai

from backoffice import armor, sdp
from backoffice.agent_v2 import MODEL

LOCATIONS = ["global", "us-central1", "europe-west4",
             "asia-south1"]


def masked(text):
    """Error messages name the project: hide it."""
    text = text.replace(armor.project(), "PROJECT")
    return re.sub(r"\d{6,}", "********", text)


def try_location(location):
    client = genai.Client(
        vertexai=True, location=location,
        project=os.environ.get("GOOGLE_CLOUD_PROJECT"))
    start = time.perf_counter()
    try:
        r = client.models.generate_content(
            model=MODEL, contents="Reply with the word ok.")
        result = (r.text or "").strip()[:12]
    except Exception as e:
        result = masked(f"{type(e).__name__}: {e}")[:70]
        if "404" in result:
            result = "not offered here (404 NOT_FOUND)"
    return result, time.perf_counter() - start


def main():
    print(f"model {MODEL}, live:")
    for loc in LOCATIONS:
        result, sec = try_location(loc)
        print(f"  {loc:<14}{sec:5.1f} s  {result}")
    here = os.environ.get("GOOGLE_CLOUD_LOCATION", "-")
    print("\nour configuration:")
    rows = [("agent model calls", here),
            ("Model Armor templates", armor.LOCATION),
            ("Sensitive Data Protection", sdp.LOCATION),
            ("KMS key ring (module 6)", "us"),
            ("Secret Manager secrets", "automatic"),
            ("Agent Runtime (lesson 51)", "us-central1"),
            ("Sessions, memory (local)", "this laptop")]
    for what, where in rows:
        print(f"  {what:<28}{where}")


if __name__ == "__main__":
    main()
