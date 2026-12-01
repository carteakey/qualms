"""Tests for qualms auto-scorer."""

from pathlib import Path
from qualms.scorer import score_output


def test_scorer_pass(tmp_path):
    code_file = tmp_path / "output.py"
    code_file.write_text("print('Target: 42')\n")

    score, verdict = score_output(code_file, expected_output=["Target: 42"])
    assert score == 100
    assert verdict == "PASS"


def test_scorer_partial(tmp_path):
    code_file = tmp_path / "output.py"
    code_file.write_text("print('Target 1')\n")

    score, verdict = score_output(code_file, expected_output=["Target 1", "Target 2"])
    assert score == 50
    assert "PARTIAL" in verdict


def test_scorer_fail(tmp_path):
    code_file = tmp_path / "output.py"
    code_file.write_text("print('Wrong')\n")

    score, verdict = score_output(code_file, expected_output=["Target 1", "Target 2"])
    assert score == 0
    assert "FAIL" in verdict


def test_scorer_crash(tmp_path):
    code_file = tmp_path / "output.py"
    code_file.write_text("raise RuntimeError('Boom')\n")

    score, verdict = score_output(code_file, expected_output=["Whatever"])
    assert score == 0
    assert "crashed" in verdict


def test_scorer_test_harness(tmp_path):
    code_file = tmp_path / "output.py"
    code_file.write_text("def add(a, b):\n    return a + b\n")

    harness = "print('Result:', add(2, 3))\n"
    score, verdict = score_output(
        code_file, expected_output=["Result: 5"], test_harness=harness
    )
    assert score == 100
    assert verdict == "PASS"
