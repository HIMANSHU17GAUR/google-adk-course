"""Pictures on the same map as words. Eight signs without a single word on them."""

from pathlib import Path

from google.genai import types

from library.build import MODEL, client, to_numbers
from library.search import similar

NAMES = {"sign_a": "no telephones", "sign_b": "dog", "sign_c": "water", "sign_d": "fire",
         "sign_e": "first aid", "sign_f": "no smoking", "sign_g": "door", "sign_h": "eating"}


def picture_to_numbers(path: Path) -> list[float]:
    picture = types.Part.from_bytes(data=path.read_bytes(), mime_type="image/png")
    answer = client.models.embed_content(
        model=MODEL, contents=[picture], config={"output_dimensionality": 768})
    return answer.embeddings[0].values


signs = {path.stem: picture_to_numbers(path) for path in sorted(Path("signs").glob("*.png"))}

for question in ("Where do I find a bandage?", "Can I call my mum here?", "Where can I have my lunch?",
                 "I want a cigarette.", "How do I get out of here?", "Can Bello come with me?"):
    numbers = to_numbers(f"task: search result | query: {question}")
    order = sorted(signs, key=lambda name: -similar(numbers, signs[name]))
    print(f"{question:28} {order[0]}  {NAMES[order[0]]:14} then: {NAMES[order[1]]}")
