"""What comes back during a call? One line for each event, and the sound in between is only counted."""

import asyncio

from agents.night_desk.agent import root_agent
from scripts.phone import Phone, say


def kind(event) -> str:
    if event.interrupted:
        return "INTERRUPTED"
    if event.turn_complete:
        return "TURN COMPLETE"
    if event.input_transcription:
        return f"guest said    {event.input_transcription.text!r}  finished={event.input_transcription.finished}"
    if event.output_transcription:
        return f"desk said     {event.output_transcription.text!r}  finished={event.output_transcription.finished}"
    if event.get_function_calls():
        return f"tool call     {event.get_function_calls()[0].name}"
    if event.get_function_responses():
        return f"tool answer   {event.get_function_responses()[0].name}"
    if event.content and event.content.parts and event.content.parts[0].inline_data:
        return "sound"
    return "usage" if event.usage_metadata else "other"


async def main():
    phone = Phone(root_agent, quiet=True)
    await phone.call(say("breakfast"))
    packets = 0
    for event in phone.events:
        if kind(event) == "sound":
            packets += 1
            continue
        if packets:
            print(f"              ... {packets} packets of sound")
            packets = 0
        if kind(event) != "other":
            print(kind(event))


if __name__ == "__main__":
    asyncio.run(main())
