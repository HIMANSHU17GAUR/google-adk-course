"""We check the calculator with numbers from our head."""

from plan import plan


def test_one_message_a_second():
    guests, copies, lines, _, problems = plan(60)
    assert guests == 5  # one a second, five seconds each
    assert copies == 2  # one works, one is the spare
    assert lines == 20
    assert problems == []


def test_two_times_the_messages_two_times_the_guests():
    assert plan(1200)[0] == 2 * plan(600)[0]


def test_it_warns_before_the_model_is_full():
    assert plan(350)[-1] == []
    assert plan(370)[-1] == ["model"]


def test_output_tokens_count_six_times():
    counted = plan(1)[3]
    assert 5_500 < counted < 5_600  # and not 2,262


def test_it_warns_before_the_database_is_full():
    assert "database" in plan(6000)[-1]
