"""The hole: the text of an error goes out, whatever we set.

The content capture is off. A tool fails, and a careless
programmer put the guest's e-mail address into the error text.
"""

import io
import logging

import desk
from keep import one_answer, spans

MAIL = "asha@example.com"
paper = io.StringIO()  # what the normal text log would write
adk = logging.getLogger("google_adk")
adk.addHandler(logging.StreamHandler(paper))
adk.propagate = False


def check_rooms(room_type: str, arrive: str, leave: str) -> dict:
    """Free rooms and the price for a stay."""
    raise ValueError(f"no booking for {MAIL}")


def places(span):
    """Every text of a span, with the name of its place."""
    yield "status", span.status.description
    for key, value in span.attributes.items():
        yield key, value
    for event in span.events:
        for key, value in event.attributes.items():
            yield f"event: {key}", value


def leaks():
    """Where can we read the address? {(span, place): times}"""
    desk.front_desk.tools = [check_rooms]
    try:
        one_answer("What does a garden-double cost?")
    except ValueError:
        pass  # the whole answer fails, too
    found = {}
    for span in spans.get_finished_spans():
        for place, value in places(span):
            if MAIL in str(value):
                key = span.name, place
                found[key] = found.get(key, 0) + 1
    return found


if __name__ == "__main__":
    print("stand-in model; content capture is off")
    print("the address of the guest is in these places:")
    for (name, place), times in leaks().items():
        print(f"  {name:<28}{place:<30}{times} x")
    text = paper.getvalue()
    print(f"and in the text log: {text.count(MAIL)} x")
    length = text.count("\n")
    print(f"this one error is {length} lines long there")
