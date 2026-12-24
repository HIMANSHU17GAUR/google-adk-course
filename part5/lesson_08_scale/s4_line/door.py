"""The same line in a web server. A full line answers 503."""

from fastapi import FastAPI, HTTPException
from line import Line, LineFull
from pydantic import BaseModel
from small_model import SmallModel

FULL = "Many guests are here. Please try again in a moment."

app = FastAPI()
line = Line(places=10, chairs=20)
model = SmallModel()


class Said(BaseModel):
    text: str


@app.post("/say")
async def say(said: Said):
    try:
        async with line.place():
            async for reply in model.generate_content_async(None):
                return {"text": reply.content.parts[0].text}
    except LineFull:
        raise HTTPException(503, FULL, {"Retry-After": "10"})
