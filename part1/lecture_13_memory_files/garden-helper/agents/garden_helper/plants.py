"""The plants of Green Corner, a small garden shop. Everything is invented, also the prices."""

import json
from pathlib import Path

PLANTS = json.loads((Path(__file__).parents[2] / "data" / "plants.json").read_text())


def find_plants(light: str) -> list[dict]:
    """Finds plants for a place. The light is sun, half shade or shade."""
    return [plant for plant in PLANTS if plant["light"] == light]
