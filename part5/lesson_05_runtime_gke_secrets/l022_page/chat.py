"""What the guest may see: turns ADK events into small messages."""

import json

from google.genai import types

ASK = "adk_request_input"  # a workflow waits for an answer
PEOPLE = {"Meera"}
FRONT_DESK = "front_desk"  # the name of our agent
BUSY = {
    "check_rooms": "Looking at our rooms ...",
    "booking": "Preparing your booking ...",
    "answering": "Reading our hotel documents ...",
    "hand_over": "Calling a person ...",
}


def parts_of(event):
    return (event.content and event.content.parts) or []


def for_the_guest(event):
    """Only these five things ever leave the server."""
    if event.author in PEOPLE:
        yield {"who": event.author, "text": parts_of(event)[0].text}
        return
    for part in parts_of(event):
        reply = part.function_response
        if reply and (reply.response or {}).get("booked"):
            yield {"booked": reply.response}  # not the model's words
        call = part.function_call
        if call and not event.partial:
            if call.name == ASK:
                yield {"ask": call.args["message"], "id": call.id}
            elif call.name in BUSY:
                yield {"busy": BUSY[call.name]}
        elif part.text and not part.thought:
            if event.author == FRONT_DESK:
                kind = "add" if event.partial else "text"
                yield {kind: part.text}


def from_the_guest(text, answer_to=None):
    """A normal message, or the answer to a question."""
    part = types.Part(text=text)
    if answer_to:
        part = types.Part(
            function_response=types.FunctionResponse(
                id=answer_to, name=ASK, response={"result": text}
            )
        )
    return types.Content(role="user", parts=[part])


def history(session):
    """The full chat again, for a page that was reloaded."""
    seen = []
    for event in session.events:
        if event.author == "user":
            for part in parts_of(event):
                reply = part.function_response
                text = (
                    reply.response["result"] if reply else part.text
                )
                seen.append({"who": "you", "text": text})
        else:
            seen += [
                m for m in for_the_guest(event) if "busy" not in m
            ]
    return seen


def as_stream(message):
    """One line in the format that every browser understands."""
    return f"data: {json.dumps(message)}\n\n"
