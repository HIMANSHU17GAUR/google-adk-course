"""Who can open which file? Names, prefixes, and a bad guest. This needs no model."""

import asyncio
import shutil

from google.adk.artifacts import FileArtifactService
from google.genai import types


async def main():
    shutil.rmtree("files", ignore_errors=True)
    files = FileArtifactService("files")

    async def save(user, talk, name, text):
        return await files.save_artifact(app_name="shop", user_id=user, session_id=talk, filename=name,
                                         artifact=types.Part.from_bytes(data=text.encode(), mime_type="text/plain"))

    async def names(user, talk):
        return await files.list_artifact_keys(app_name="shop", user_id=user, session_id=talk)

    await save("nora", "march", "plan.txt", "sunflowers")
    await save("nora", "march", "user:garden.txt", "terrace, tree, fence, pond")
    print("Nora, in march: ", await names("nora", "march"))
    print("Nora, in may:   ", await names("nora", "may"))
    print("Ole, in march:  ", await names("ole", "march"))
    for name in ("../../ole/secret.txt", "/etc/hosts", "user:../../../key.txt"):
        try:
            print(name, "-> version", await save("nora", "march", name, "I was here"))
        except Exception as error:
            print(f"{name:<24} {type(error).__name__}: {str(error)[:62]}")
    print("version:", await save("nora", "march", "plan.txt", "roses"))
    await files.delete_artifact(app_name="shop", user_id="nora", session_id="march", filename="plan.txt")
    print("after deleting: ", await names("nora", "march"))


if __name__ == "__main__":
    asyncio.run(main())
