"""Ask the deployed agent to read its secret. The answer
shows whether its identity has access.

    python call_agent.py
"""
import asyncio

import agentplatform

from common import LOCATION, STATE, masked, project

ASK = "Check the supplier key, please."


async def main():
    client = agentplatform.Client(
        project=project(), location=LOCATION,
        http_options=dict(api_version="v1beta1"))
    remote = client.runtimes.get(name=STATE.read_text())
    s = await remote.async_create_session(user_id="priya")
    print(f"priya: {ASK}")
    async for ev in remote.async_stream_query(
            user_id="priya", session_id=s["id"], message=ASK):
        parts = (ev.get("content") or {}).get("parts", [])
        for part in parts:
            if "function_call" in part:
                name = part["function_call"]["name"]
                print(f"  tool: {name}")
            if "function_response" in part:
                r = part["function_response"]["response"]
                print(f"  result: {masked(str(r))}")
            if part.get("text"):
                print(f"agent: {part['text'].strip()}")


if __name__ == "__main__":
    asyncio.run(main())
