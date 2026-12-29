"""What do you know about me? Nora reads her notes, corrects one, and says something private."""

import asyncio

from agents.garden_helper.notebook import Notebook
from agents.garden_helper.notes import open_helper
from scripts.helper import APP, Shop
from scripts.notebook_exam import ANSWERS, conversation
from scripts.season import SPRING


async def main():
    notebook = Notebook(":memory:")
    for talk, answers in zip(SPRING, ANSWERS):
        await notebook.add_session_to_memory(conversation(talk, answers).model_copy(update={"app_name": APP}))
    shop = Shop(open_helper, memory=notebook)
    for sentence in ("Hello, it's Nora. What do you know about me?", "We will not build the pond. Please delete that.",
                     "And I am allergic to bees, please remember that."):
        result = await shop.say("nora", "may", sentence)
        print(f"\nNora:  {sentence}\n       tools: {', '.join(result.tools) or '-'}")
        for button in result.waiting:
            print(f"       button: may I save this? {button.args['originalFunctionCall']['args']}\nNora:  presses yes")
            result = await shop.press("nora", "may", button, yes=True)
        print("agent:", result.text)
    print("\n" + "\n".join(f"{number:>2}  {text}" for number, _, text, _ in notebook.facts(APP, "nora")))


if __name__ == "__main__":
    asyncio.run(main())
