"""Opens the three pages, while three guests wait for an answer.

No server, no model and no cloud. A stand-in browser asks.
"""

from app import answering_now, app
from fastapi.testclient import TestClient

browser = TestClient(app)

if __name__ == "__main__":
    answering_now.update({"Asha", "Ravi", "Meera"})
    for path in ("/health", "/ready", "/metrics"):
        answer = browser.get(path)
        print(answer.status_code, path)
        print(answer.text.strip(), "\n")
