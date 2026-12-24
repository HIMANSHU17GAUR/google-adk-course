"""Does each tool call land in the right group?"""

import own_number


def test_the_groups():
    own_number.four_answers()
    ours = {
        (
            p.attributes["tool"],
            p.attributes["hotel"],
            p.attributes["outcome"],
        ): p.value
        for p in own_number.points("staydesk.tool.calls")
    }
    assert ours == {
        ("check_rooms", "garden", "ok"): 2,
        ("check_rooms", "garden", "error"): 1,
        ("answering", "none", "ok"): 1,
    }
    adk = own_number.points("gen_ai.execute_tool.duration")
    failed = [p.count for p in adk if "error.type" in p.attributes]
    assert failed == [1]  # ADK sees the failure, but no hotel
