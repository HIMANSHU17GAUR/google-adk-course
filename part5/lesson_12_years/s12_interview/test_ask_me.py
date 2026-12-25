from ask_me import ALL


def test_thirty_questions_and_each_has_an_answer():
    assert len(ALL) == 30
    assert all(len(pair) == 2 and all(pair) for pair in ALL)


def test_no_question_twice():
    assert len({question for question, _ in ALL}) == 30
