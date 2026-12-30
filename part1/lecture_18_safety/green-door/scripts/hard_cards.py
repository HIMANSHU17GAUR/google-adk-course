"""Three card numbers that a pattern can't see. python -m scripts.hard_cards"""

import asyncio
from pathlib import Path

from google import genai
from google.genai import types

from practice.cards import hide_cards


def pattern(text: str) -> str:
    return "found" if hide_cards(text) != text else "nothing found"


async def model_sees_a_card(*parts) -> str:
    answer = await genai.Client().aio.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[
            *parts,
            "Is there a number of a payment card in it? Answer only with yes or no.",
        ],
    )
    return "found" if answer.text.strip().lower().startswith("yes") else "nothing found"


async def main():
    words = "My card is four one one one, one one one one, one one one one, one one one one."
    two = ["My card starts with 4111 1111,", "and then comes 1111 1111."]
    photo = types.Part.from_bytes(
        data=Path("photos/card.jpg").read_bytes(), mime_type="image/jpeg"
    )
    print(f"{'':<24}{'pattern':<18}small model")
    print(f"{'in words':<24}{pattern(words):<18}{await model_sees_a_card(words)}")
    found = ", ".join({pattern(one) for one in two})
    seen = await model_sees_a_card(*two)
    print(f"{'in two messages':<24}{found:<18}{seen}   (only if it gets both!)")
    print(f"{'in a photo':<24}{'sees no text':<18}{await model_sees_a_card(photo)}")


if __name__ == "__main__":
    asyncio.run(main())
