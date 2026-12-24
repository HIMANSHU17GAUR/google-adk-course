"""Talks to StayDesk in Agent Runtime, from your terminal.

  python ask.py 1234 "Can I bring my dog to Seaview?"
  python ask.py 1234 "And how much is it?" --chat 5678
"""

import argparse
import asyncio
import time

import agentplatform
import google.auth


def words(event):
    """Only the text for the guest."""
    if event.get("author") != "front_desk":
        return
    for part in (event.get("content") or {}).get("parts", []):
        if part.get("text") and not part.get("thought"):
            yield part["text"]


async def main(number, question, chat):
    _, project = google.auth.default()
    client = agentplatform.Client(
        project=project, location="us-central1"
    )
    home = (
        f"projects/{project}/locations/us-central1/"
        f"reasoningEngines/{number}"
    )
    staydesk = client.runtimes.get(name=home)

    if not chat:
        new = await staydesk.async_create_session(user_id="asha")
        chat = new["id"]
    print("chat:    ", chat)
    print("guest:   ", question)

    start = time.perf_counter()
    async for event in staydesk.async_stream_query(
        user_id="asha", session_id=chat, message=question
    ):
        for text in words(event):
            print("staydesk:", text)
    print(f"time:     {time.perf_counter() - start:.1f} s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("number")
    parser.add_argument("question")
    parser.add_argument("--chat")
    asyncio.run(main(**vars(parser.parse_args())))
