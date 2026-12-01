"""Tests for qualms run persistence and blind evaluation logic."""

import json
from pathlib import Path
from qualms.runner import RunResult
from qualms.results import save_run, load_run
from qualms.cli import _blindify


def test_save_and_load_run(tmp_path):
    results = [
        RunResult(
            model_name="Model-X",
            prompt_name="Fibonacci",
            raw_output="print(55)",
            code_output="print(55)",
            prompt_tokens=10,
            completion_tokens=20,
            prompt_tk_s=100.0,
            gen_tk_s=25.0,
            total_time_s=1.2,
        ),
        RunResult(
            model_name="Model-Y",
            prompt_name="Fibonacci",
            raw_output="print(55)",
            code_output="print(55)",
            prompt_tokens=12,
            completion_tokens=22,
            prompt_tk_s=110.0,
            gen_tk_s=30.0,
            total_time_s=1.0,
        ),
    ]

    run_dir = save_run(results, "Fibonacci", output_dir=tmp_path)
    assert run_dir.exists()
    assert (run_dir / "metadata.json").exists()
    assert (run_dir / "model_x" / "output.txt").exists()
    assert (run_dir / "model_x" / "output.py").exists()
    assert (run_dir / "model_x" / "perf.json").exists()

    loaded = load_run(run_dir)
    assert loaded["metadata"]["prompt_name"] == "Fibonacci"
    assert "model_x" in loaded["models"]
    assert loaded["models"]["model_x"]["gen_tk_s"] == 25.0


def test_blindify():
    results = [
        RunResult(model_name="Model-A", prompt_name="P", raw_output="A"),
        RunResult(model_name="Model-B", prompt_name="P", raw_output="B"),
        RunResult(model_name="Model-C", prompt_name="P", raw_output="C"),
    ]

    anon_results, blind_key = _blindify(results)
    assert len(anon_results) == 3
    assert len(blind_key) == 3

    # Ensure all original models are present in blind_key values
    original_models = {r.model_name for r in results}
    assert set(blind_key.values()) == original_models

    # Ensure anon names start with 'Model '
    for r in anon_results:
        assert r.model_name.startswith("Model ")
