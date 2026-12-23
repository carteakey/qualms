"""The sandbox that runs model-written code. Needs bubblewrap and a user systemd, so it is skipped on CI."""

import importlib.util
import shutil
import subprocess
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("render", Path(__file__).parent.parent / "benchmarks/quantbench/render.py")
render = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render)

ready = shutil.which("bwrap") and shutil.which("systemd-run") and render.LIBS.is_dir()
ready = ready and not subprocess.run(["systemd-run", "--user", "--scope", "--quiet", "true"], capture_output=True, check=False).returncode
TASK = {"harness": "print('sum', add(2, 3))", "expected": ["sum 5"]}


@pytest.mark.skipif(not ready, reason="no sandbox here")
@pytest.mark.parametrize(("body", "checks"), [
    ("def add(a, b):\n    return a + b", {"runs": True, "correct": True}),
    ("import numpy, scipy, pandas, sklearn\ndef add(a, b):\n    return a + b", {"runs": True, "correct": True}),
    ("def add(a, b):\n    return a - b", {"runs": True, "correct": False}),
    ("def add(a, b):\n    raise ValueError", {"runs": False, "correct": False}),
    ("import socket\nsocket.create_connection(('1.1.1.1', 443), 3)", {"runs": False, "correct": False}),
    (f"open({str(Path(__file__).resolve())!r})", {"runs": False, "correct": False}),
    ("open('/libs/planted.py', 'w')", {"runs": False, "correct": False}),
])
def test_code_answers_are_judged_in_a_sandbox(body, checks):
    assert render.code(f"Here:\n```python\n{body}\n```", TASK)["checks"] == checks


def test_an_answer_without_code_fails():
    assert render.code("I cannot do that.", TASK)["checks"] == {"runs": False}
