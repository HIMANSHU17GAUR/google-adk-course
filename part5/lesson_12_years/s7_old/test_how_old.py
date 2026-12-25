import pytest
from how_old import jump, who_says_no


@pytest.mark.parametrize(
    "have, new, size",
    [
        ("2.34.0", "3.12.0", "big"),
        ("1.10.0", "1.11.2", "new things"),
        ("0.168.1", "0.168.4", "repair"),
    ],
)
def test_the_first_changed_number_counts(have, new, size):
    assert jump(have, new) == size


def test_adk_does_not_accept_every_version():
    assert "google-adk" in who_says_no("websockets", "17.4")
