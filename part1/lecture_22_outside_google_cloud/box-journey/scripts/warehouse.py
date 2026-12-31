"""The helper inside of the warehouse. It only goes out, and nobody can come in: python -m scripts.warehouse"""

import asyncio

from common import letterbox

SHELF = {"coffee grinder": 14, "blue raincoat": 0, "lamp": 52}  # in real life: the old warehouse program
JOBS = {"shelf": lambda thing: f"{SHELF[thing]} pieces" if thing in SHELF else "We don't have this thing."}


async def main():
    await letterbox.run(letterbox.TABLE)
    print("I look into the letterbox, again and again", flush=True)
    while True:
        letter = await letterbox.run(letterbox.TAKE)
        if not letter:
            await asyncio.sleep(0.3)
            continue
        job = JOBS.get(letter["job"])  # only jobs from our list, never a free command
        answer = job(letter["words"].lower().strip()) if job else "I don't do that."
        await letterbox.run("UPDATE letters SET answer = :answer WHERE id = :id", answer=answer, id=letter["id"])
        print(f"letter {letter['id']}: {letter['job']} {letter['words']} -> {answer}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
