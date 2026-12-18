"""Talks to the deployed workflow on Agent Runtime."""
import asyncio
import subprocess

import agentplatform

PROJECT = subprocess.run(
    ["gcloud", "config", "get-value", "project"],
    capture_output=True, text=True).stdout.strip()
client = agentplatform.Client(project=PROJECT,
                              location="us-central1")
NAME = "adk-course-refund"


def find_engine():
    for engine in client.runtimes.list():
        if engine.api_resource.display_name == NAME:
            # list() gives summaries; get() adds the methods
            return client.runtimes.get(
                name=engine.api_resource.name)
    raise SystemExit(f"{NAME} not found")


async def main():
    remote = find_engine()
    print(f"found: {NAME} (ENGINE_ID hidden)")
    session = await remote.async_create_session(
        user_id="asha")
    asks = ["Order A-1001 arrived broken, refund Rs 1200",
            "Refund TV order A-2002, it cost Rs 40000"]
    for text in asks:
        print("ASK:", text)
        async for event in remote.async_stream_query(
                user_id="asha", session_id=session["id"],
                message=text):
            if event.get("author") == "reader":
                continue
            content = event.get("content") or {}
            for part in content.get("parts", []):
                if "text" in part:
                    print("  CLOUD:", part["text"])


asyncio.run(main())
