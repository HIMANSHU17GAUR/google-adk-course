"""Ana writes the number of her card into the chat. What do we save?"""

import asyncio
import sys
from pathlib import Path

from agents.case_desk.agent import root_agent
from agents.case_desk.careful import HideCards
from scripts.helper import Chat
from scripts.storage import storage


async def main():
    Path("private.db").unlink(missing_ok=True)
    plugins = [HideCards()] if "--careful" in sys.argv else ()
    chat = Chat(root_agent, storage("file", "private.db"), plugins=plugins)
    answer = await chat.say("I am Ana, order 1042. The zip is broken, I want my money back. "
                            "My card is 4111 1111 1111 1111.")
    print("agent:", answer.text)
    print("saved:", (await chat.session()).events[0].content.parts[0].text)
    print("the number is in the file:", "yes" if b"4111 1111" in Path("private.db").read_bytes() else "no")


if __name__ == "__main__":
    asyncio.run(main())
