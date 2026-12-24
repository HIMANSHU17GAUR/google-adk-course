"""Knocks on every door without a password."""

from app import app
from fastapi.testclient import TestClient

visitor = TestClient(app)
for route in app.routes:
    path = route.path.replace("{number}", "1")
    for way in sorted(route.methods - {"HEAD"}):
        answer = visitor.request(way, path)
        print(answer.status_code, way, path)
