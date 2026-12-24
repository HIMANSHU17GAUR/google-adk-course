from percentiles import average, percentile

TEN = [3, 1, 2, 5, 4, 6, 7, 8, 9, 100]


def test_the_middle_of_ten():
    assert percentile(TEN, 50) == 5


def test_nine_of_ten_waited_nine_or_less():
    assert percentile(TEN, 90) == 9


def test_one_bad_answer_moves_the_average_only():
    assert average(TEN) == 14.5
    assert percentile(TEN, 50) == 5
