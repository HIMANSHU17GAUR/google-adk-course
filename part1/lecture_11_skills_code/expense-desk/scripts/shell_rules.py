"""The rules of the shell tool, without a model. We play the model, and say yes to everything."""

import asyncio
import os
from types import SimpleNamespace

from google.adk.tools.tool_confirmation import ToolConfirmation

from scripts.shell import shell

YES = SimpleNamespace(tool_confirmation=ToolConfirmation(confirmed=True))
COMMANDS = ["grep -c taxi january.csv", "rm january.csv", "./grep taxi january.csv",
            "grep taxi january.csv | wc -l", "grep PROJECT ../.env.example", "sort -o sorted.csv january.csv"]


async def main():
    for command in COMMANDS:
        answer = await shell.run_async(args={"command": command}, tool_context=YES)
        text = answer.get("error") or f"code {answer['returncode']}: {(answer['stdout'] + answer['stderr']).strip()}"
        print(f"{command:34} {' '.join(text.split())[:110]}")
    if os.path.exists("receipts/sorted.csv"):
        print("a new file, with", os.path.getsize("receipts/sorted.csv"), "bytes")
        os.remove("receipts/sorted.csv")


if __name__ == "__main__":
    asyncio.run(main())
