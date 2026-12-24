"""The facts of this folder, as tests."""

import os
import subprocess
import sys

import web_end
from door import parts
from lost import try_one
from send import HOME, answer_once


def test_without_an_address_nothing_leaves():
    assert answer_once() == []


def test_one_address_is_enough_for_all_three():
    visits = answer_once(OTEL_EXPORTER_OTLP_ENDPOINT=HOME)
    assert {path for path, _ in visits} == {
        "/v1/traces",
        "/v1/metrics",
        "/v1/logs",
    }
    assert all(parts(path, text) for path, text in visits)
    assert not any(b"asha" in text.lower() for _, text in visits)


def test_a_killed_program_loses_its_last_pack():
    assert try_one("batch", "polite")[1] == 6
    assert try_one("batch", "killed")[1] == 0
    assert try_one("simple", "killed")[1] == 6


def spans(**more):
    text = subprocess.run(
        [sys.executable, "flag.py"],
        env={**os.environ, **more},
        capture_output=True,
        text=True,
    ).stdout
    rows = [row[16:].split() for row in text.split("\n")[2:5]]
    return [int(row[0]) for row in rows]


def test_the_flag_decides():
    assert spans() == [7, 7, 0]
    assert spans(OTEL_TRACES_SAMPLER="always_on") == [7, 7, 7]


def test_the_web_server_does_not_send_the_last_pack():
    assert web_end.try_one("nothing") == 0
    assert web_end.try_one("shutdown") == 7
