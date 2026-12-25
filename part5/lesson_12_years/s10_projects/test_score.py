from pathlib import Path

from score import score


def points(folder):
    pairs = score(folder).values()
    return [bool(a) + bool(a and b) for a, b in pairs]


def test_an_empty_folder_gets_almost_nothing(tmp_path):
    assert sum(points(tmp_path)) == 2  # there is no secret in it


def test_a_secret_is_found(tmp_path):
    (tmp_path / "x.txt").write_text("key = " + "AIza" + "x" * 35)
    assert sum(points(tmp_path)) == 0


def test_the_final_staydesk_has_everything():
    assert set(points(Path("../final"))) == {2}
