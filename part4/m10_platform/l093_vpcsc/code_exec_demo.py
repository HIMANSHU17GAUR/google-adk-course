"""Where does the agent's code run? The same Python, run by
two of ADK's code executors. A fake secret is planted in
this process's environment first. Real model.

    python code_exec_demo.py
"""
import asyncio
import os

from google.adk import Agent
from google.adk.code_executors import BuiltInCodeExecutor
from google.adk.code_executors import UnsafeLocalCodeExecutor
from google.adk.runners import InMemoryRunner
from google.genai import types

from backoffice.agent_v2 import MODEL
from scoreboard import serve_pages

os.environ["DEMO_DB_PASSWORD"] = "fake-pass-123"
CODE = """import os, pathlib, urllib.request
print("secret:", os.environ.get("DEMO_DB_PASSWORD"))
print("staff file:", pathlib.Path("identity").exists())
url = "http://127.0.0.1:8770/prices.html"
try:
    urllib.request.urlopen(url, timeout=3)
    print("our server: reached")
except Exception as e:
    print("our server:", type(e).__name__)
"""
ASK = ("Run exactly this Python code once and show what it "
       f"printed:\n```python\n{CODE}```")


async def run(executor):
    agent = Agent(name="analyst", model=MODEL,
                  instruction="You are a data analyst.",
                  code_executor=executor)
    runner = InMemoryRunner(agent=agent, app_name="analyst")
    s = await runner.session_service.create_session(
        app_name="analyst", user_id="staff")
    msg = types.Content(role="user",
                        parts=[types.Part(text=ASK)])
    out = []
    async for ev in runner.run_async(
            user_id="staff", session_id=s.id,
            new_message=msg):
        for part in (ev.content.parts if ev.content else []):
            result = part.code_execution_result
            if result and result.output:
                out += result.output.strip().splitlines()
    return [x for x in out if not x.startswith("Code exec")]


def main():
    serve_pages()
    for executor in (UnsafeLocalCodeExecutor(),
                     BuiltInCodeExecutor()):
        print(f"\n=== {type(executor).__name__}")
        for attempt in range(3):
            lines = asyncio.run(run(executor))
            if lines:
                break
            print("  (the model ran no code; asking again)")
        for line in lines:
            print(f"  {line[:70]}")


if __name__ == "__main__":
    main()
