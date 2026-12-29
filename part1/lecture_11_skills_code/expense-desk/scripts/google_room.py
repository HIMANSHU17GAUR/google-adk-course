"""Code that the model writes, and that runs in a closed room at Google. We look at the code, not only at the answer."""

import asyncio
from pathlib import Path

from google.adk.agents import Agent
from google.adk.code_executors import BuiltInCodeExecutor
from google.genai import types

from scripts.helper import ask

agent = Agent(name="calculator", model="gemini-3.8-flash", code_executor=BuiltInCodeExecutor(),
              instruction="Solve it with Python code. Answer in one short sentence.")


def show(question, result):
    print(f"\n{question}")
    code = [line for line in "\n".join(result.code).splitlines() if line.strip()]
    for line in (code if len(code) < 8 else code[:2] + ["..."] + code[-4:]):
        print("   |", line[:96])
    print("prints:", " / ".join(line for text in result.output for line in text.split("\n") if line.strip())[:100])
    print("agent: ", result.text.strip()[:100])


async def main():
    january = types.Part.from_bytes(data=Path("receipts/january.csv").read_bytes(), mime_type="text/csv")
    for question, files in (("How much did each person spend in January?", [january]),
                            ("Open https://example.com with code. What is the title?", [])):
        show(question, await ask(agent, question, *files))


if __name__ == "__main__":
    asyncio.run(main())
