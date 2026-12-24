"""A stand-in for the far agent. It breaks in the middle.

It sends two lines. First, StayDesk calls a tool. Then comes the
last line of the stream: the model has no time, error 429.
"""

import json

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI()
CALL = {
    "author": "front_desk",
    "content": {
        "role": "model",
        "parts": [{"functionCall": {"name": "check_rooms"}}],
    },
}
# the last line, in the form that the documentation shows
END = {
    "code": 429,
    "message": "429 RESOURCE_EXHAUSTED...",
    "errorCode": "429",
    "errorMessage": "429 RESOURCE_EXHAUSTED...",
}


@app.post("/v1/{home:path}:streamQuery")
async def stream(home: str):
    lines = (json.dumps(event) + "\n" for event in (CALL, END))
    return StreamingResponse(lines, media_type="application/json")
