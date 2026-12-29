"""Three conversations of Nora in spring. The other programs of this lesson use them."""

SPRING = {
    "march": ["I am Nora. We have a dog, Balu. He is one year old, and he eats every plant he finds!",
              "What can I plant next to the terrace? There is a lot of sun."],
    "april": ["Hello, it's Nora. I want everything organic, please, no chemicals. What can I plant for my children to eat?",
              "Good. I only have time on Sundays, so it should be easy."],
    "early may": ["Nora again. The sunflowers from March are all gone, the snails ate them!",
                  "Okay, thank you. We will build a small pond in June."]}


async def spring(shop, user="nora"):
    """Nora has these conversations, and afterwards each one goes into the memory."""
    for talk, sentences in SPRING.items():
        for sentence in sentences:
            await shop.say(user, talk, sentence)
        await shop.memory.add_session_to_memory(await shop.session(user, talk))
