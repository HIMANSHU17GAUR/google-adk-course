"""The planner draws a plan of the garden, and keeps every version of it."""

import io

from google.adk.agents import Agent
from google.adk.tools import ToolContext
from google.genai import types
from PIL import Image, ImageDraw, ImageFont

PLACES = {"terrace": (40, 300, 300, 440), "tree": (520, 60, 760, 260), "fence": (40, 40, 480, 110),
          "pond": (400, 300, 760, 440)}


def picture(beds: dict[str, str]) -> bytes:
    """Draws the garden from above, as a PNG."""
    image, font = Image.new("RGB", (800, 480), "#dcebc8"), ImageFont.load_default(24)
    draw = ImageDraw.Draw(image)
    for place, box in PLACES.items():
        plant = beds.get(place, "")
        draw.rounded_rectangle(box, 18, fill="#8fbf6b" if plant else "#c9b79c", outline="#4d6b3c", width=3)
        draw.text((box[0] + 16, box[1] + 10), place, fill="#33421f", font=ImageFont.load_default(18))
        draw.text((box[0] + 16, box[1] + 32), plant or "empty", fill="#16240a", font=font)
    file = io.BytesIO()
    image.save(file, "PNG")
    return file.getvalue()


async def draw_plan(terrace: str, tree: str, fence: str, pond: str, tool_context: ToolContext) -> dict:
    """Draws the plan of the garden. Say which plant comes to the terrace, under the tree, to the fence and to the pond.
    An empty text means: nothing there."""
    beds = {"terrace": terrace, "tree": tree, "fence": fence, "pond": pond}
    version = await tool_context.save_artifact("plan.png", types.Part.from_bytes(data=picture(beds), mime_type="image/png"),
                                               custom_metadata={"beds": str(beds)})
    tool_context.state["beds"] = beds                       # the small facts go into the state, the picture does not
    return {"file": "plan.png", "version": version}


INSTRUCTION = """You plan gardens. Draw a new plan after each wish of the customer. Change only what the customer wants.
The plan of now: {beds?}
Then say in one short sentence what is new."""

planner = Agent(name="planner", model="gemini-3.8-flash", instruction=INSTRUCTION, tools=[draw_plan])
