"""The notebook and the alarm, without a model."""

import json

from scripts.alarm import main, values
from scripts.report import late, table
from watch.meter import short

GOOD = [
    {"what": "answer", "feature": "order", "seconds": 2.0},
    {"what": "model", "feature": "order", "tokens_in": 500, "tokens_out": 40, "dollars": 0.0003, "seconds": 1},
    {"what": "tool", "feature": "order", "tool": "find_order", "ok": True, "seconds": 0.1},
]


def save(path, lines):
    path.write_text("\n".join(json.dumps(x) for x in lines))
    return str(path)


def test_cost_for_each_feature():
    row = table(GOOD, "feature")["order"]
    assert (row["answers"], row["calls"], row["in"]) == (1, 1, 500)


def test_95_of_100():
    assert late(list(range(100)), 0.5) == 50
    assert late(list(range(100)), 0.95) == 95


def test_no_real_names():
    assert short("Aylin") == short("Aylin") != short("Bo")
    assert "Aylin" not in short("Aylin")


def test_a_good_day_is_quiet(tmp_path):
    assert main(save(tmp_path / "a", GOOD)) == 0


def test_a_slow_day_is_an_alarm(tmp_path):
    assert main(save(tmp_path / "a", [GOOD[0] | {"seconds": 9}, *GOOD[1:]])) == 1


def test_a_broken_tool_is_an_alarm(tmp_path):
    assert values([*GOOD[:2], GOOD[2] | {"broken": "ConnectionError"}])[0] == 100


def test_silence_is_an_alarm(tmp_path):
    assert main(save(tmp_path / "a", [])) == 1


def test_a_broken_model_costs_nothing():
    dead = {k: v for k, v in GOOD[1].items() if k not in ("tokens_in", "tokens_out", "dollars")}
    assert table([*GOOD, dead | {"broken": "ClientError"}], "feature") == table(GOOD, "feature")
