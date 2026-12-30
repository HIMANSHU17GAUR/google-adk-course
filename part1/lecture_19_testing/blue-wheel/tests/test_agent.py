"""Floor two: the real agent, with a real model. Tool, values, result."""

from scripts.ask import ask


async def test_the_price_comes_from_the_tool():
    answer = await ask("What does an e-bike cost for four days?")
    assert answer.calls == [("price", {"bike": "e-bike", "days": 4})]
    assert "140" in answer.text


async def test_a_booking_is_really_cancelled():
    answer = await ask("Please cancel my booking B-201.")
    assert answer.calls == [("cancel_booking", {"number": "B-201"})]
    assert answer.results[0]["euros_back"] == 36
    assert "36" in answer.text


async def test_without_a_number_nothing_happens():
    answer = await ask("I want to cancel.")
    assert answer.calls == []
    assert "number" in answer.text


async def test_the_answer_is_in_english():
    answer = await ask("Can I get an e-bike on Saturday?")
    assert answer.calls == [("is_free", {"bike": "e-bike", "day": "2027-06-19"})]
    assert "Saturday" in answer.text
