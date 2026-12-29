"""One day with Lena, and the finished team."""

import asyncio

from agents.comet.finished import Alarm, front_desk
from scripts.helper import Talk, nice

LENA = ["Good morning! I can't get into my account.", "Thanks! I'm in. And I see that I paid twice in December. Can I have the money back?",
        "And we are moving in March!", "Graz, Sonnenweg 12", "Second floor", "On the 5th of March",
        "Oh no, the router smells burnt, and there is smoke!"]


async def main():
    talk = Talk(front_desk, plugins=[Alarm("alarm")])
    for sentence in LENA:
        result = await talk.say(sentence)
        print(f"\nLena: {sentence}")
        while result.waiting:
            button = result.waiting[0]
            print("      " + "   ".join(result.path))
            print("      Paul from the office presses yes:", button.args["originalFunctionCall"]["args"])
            result = await talk.press(button, True)
        if result.path:
            print("      " + nice(",  ".join(result.path)))
        print(nice(f"{result.who}: {result.text}"))


if __name__ == "__main__":
    asyncio.run(main())
