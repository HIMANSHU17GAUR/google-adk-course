"""Is the tree complete, and is every time inside its parent?"""

import asyncio

import desk
import pytest
from failed import ENDS, try_one
from tree import kept, rows

desk.model.speed = 20
TOOLS = list(desk.front_desk.tools)


def names(question):
    desk.front_desk.tools = TOOLS
    kept.clear()
    asyncio.run(desk.ask(question))
    found = kept.get_finished_spans()
    return [(depth, s.name) for depth, s in rows(found)], found


def test_the_price_question():
    tree, _ = names("What does a garden-double cost?")
    assert tree == [
        (0, "invoke_workflow front_desk"),
        (1, "invoke_agent front_desk"),
        (2, "generate_content stand-in"),
        (2, "execute_tool check_rooms"),
        (3, "database free rooms"),
        (2, "generate_content stand-in"),
    ]


def test_all_spans_have_one_trace_id():
    tree, found = names("Can I bring my dog to Seaview?")
    assert len({span.context.trace_id for span in found}) == 1
    assert len(tree) == len(found) == 9  # nobody is lost


def test_two_questions_have_two_trace_ids():
    _, one = names("What does a room cost?")
    _, two = names("What does a room cost?")
    assert one[0].context.trace_id != two[0].context.trace_id


@pytest.mark.parametrize(
    "end, wanted",
    [
        *zip(
            ENDS.values(),
            [
                ("TimeoutError", "error"),
                ("TOOL_ERROR", "looks fine"),
                ("looks fine", "looks fine"),
                ("looks fine", "error"),
            ],
        )
    ],
)
def test_who_notices_a_failed_tool(end, wanted):
    assert try_one(end) == wanted
