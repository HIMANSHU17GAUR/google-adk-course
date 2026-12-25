from datetime import date

import dates


def test_a_new_name_without_a_date_is_found(
    tmp_path, monkeypatch
):
    (tmp_path / "agent.py").write_text('MODEL = "gemini-9-tin"')
    monkeypatch.setattr(dates, "BOX", tmp_path)
    assert dates.main(date(2027, 1, 5)) is True


def test_quiet_in_january_and_loud_in_march():
    name = "gemini-3.5-flash"
    assert dates.days_left(name, date(2027, 1, 5)) > dates.EARLY
    assert dates.days_left(name, date(2027, 3, 1)) < dates.EARLY


def test_the_date_is_not_the_name_with_a_dot(tmp_path):
    (tmp_path / "a.py").write_text("We use gemini-3.5-flash.")
    assert list(dates.names_in(tmp_path)) == ["gemini-3.5-flash"]
