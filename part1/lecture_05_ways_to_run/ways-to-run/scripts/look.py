"""One event under the magnifying glass: the fields that you need in real life."""

import asyncio

from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner

from agents.parcel_agent.agent import root_agent

load_dotenv()


async def main():
    runner = InMemoryRunner(agent=root_agent)
    events = await runner.run_debug("Where is parcel A102?", quiet=True)
    for number, event in enumerate(events, 1):
        print(f"--- event {number} from {event.author}")
        print("  run      ", event.invocation_id)
        print("  final?   ", event.is_final_response())
        for call in event.get_function_calls():
            print("  call     ", call.name, call.args)
        for answer in event.get_function_responses():
            print("  result of", answer.name)
        if event.usage_metadata:
            print("  tokens   ", event.usage_metadata.total_token_count)
        if event.finish_reason:
            print("  stopped  ", event.finish_reason.name)


asyncio.run(main())
