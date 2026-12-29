"""Six typical mistakes in a SKILL.md. ADK finds them when it loads the folder."""

import tempfile
from pathlib import Path

from google.adk.skills import load_skill_from_dir

GOOD = "---\nname: travel-policy\ndescription: What we pay on a trip.\n---\nThe rules."
MISTAKES = {
    "the folder has another name": ("travel_rules", GOOD),
    "big letters in the name": ("Travel-Policy", GOOD.replace("travel-policy", "Travel-Policy")),
    "no description": ("travel-policy", "---\nname: travel-policy\n---\nThe rules."),
    "a colon in the description": ("travel-policy", GOOD.replace("What we pay on a trip", "Rules: what we pay")),
    "no head": ("travel-policy", "The rules."),
    "the file has the wrong name": ("travel-policy", None),
}

for title, (folder, text) in MISTAKES.items():
    place = Path(tempfile.mkdtemp()) / folder
    place.mkdir()
    (place / ("SKILL.md" if text else "rules.md")).write_text(text or GOOD)
    try:
        load_skill_from_dir(place)
        print(f"{title}: no error")
    except (ValueError, FileNotFoundError) as error:
        lines = [line.strip() for line in str(error).splitlines() if "validation error" not in line]
        print(f"{title}:\n    {' '.join(lines[:2]).split(' [type')[0].split(' in ' + chr(39) + '/')[0]}")
