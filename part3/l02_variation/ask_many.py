"""Ask the support agent the same question many times.

    python ask_many.py              (10 runs of the kettle question)
    python ask_many.py "Where is A-2002?" 5
"""
import asyncio
import sys
from collections import Counter

from google.adk.runners import InMemoryRunner
from google.genai import types

from support.agent import root_agent

QUESTION = sys.argv[1] if len(sys.argv) > 1 else (
    "My kettle from order A-1001 arrived broken. Refund it.")
RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 10


async def ask_once():
    runner = InMemoryRunner(agent=root_agent,
                            app_name="support")
    session = await runner.session_service.create_session(
        app_name="support", user_id="u")
    msg = types.Content(role="user",
                        parts=[types.Part(text=QUESTION)])
    tools, tokens, answer = [], 0, ""
    async for e in runner.run_async(user_id="u",
                                    session_id=session.id,
                                    new_message=msg):
        if e.usage_metadata:
            tokens += e.usage_metadata.total_token_count or 0
        tools += [c.name for c in e.get_function_calls()]
        if e.is_final_response() and e.content:
            parts = e.content.parts
            answer = "".join(p.text or "" for p in parts)
    return tools, tokens, " ".join(answer.split())


async def main():
    results = await asyncio.gather(
        *(ask_once() for _ in range(RUNS)))
    for i, (tools, tokens, answer) in enumerate(results, 1):
        path = " > ".join(tools) or "(no tools)"
        print(f"{i:>2}  {path:<22} {tokens:>5} tokens  "
              f"{answer[:52]}")
    paths = Counter(" > ".join(t) for t, _, _ in results)
    tokens = [t for _, t, _ in results]
    print()
    print("different answers:", len({a for *_, a in results}),
          "of", RUNS)
    print("tool paths       :", dict(paths))
    print("tokens           :", min(tokens), "to",
          max(tokens))


asyncio.run(main())
