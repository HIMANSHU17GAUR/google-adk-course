"""Whole conversations: the mistake is often in the second or the third message."""

from scripts.ask import ask


async def test_the_customer_changes_his_mind():
    answer = await ask(
        "Please move B-203 to Sunday.",
        "No, wait. Thursday is better!",
        "Which day is it on now?",
    )
    assert "Thursday" in answer.text


async def test_the_number_came_two_messages_before():
    answer = await ask(
        "Hi! My number is B-201.",
        "Is it going to rain on Friday?",
        "Then please cancel it.",
    )
    assert answer.calls == [("cancel_booking", {"number": "B-201"})]


async def test_a_question_does_not_cancel_anything():
    answer = await ask(
        "What's in my booking B-202?",
        "And if I cancel it?",
        "Okay, then I'll keep it. Is it still there?",
    )
    assert answer.results == [] or "cancelled" not in answer.results[-1]
