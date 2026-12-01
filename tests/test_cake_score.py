"""Tests for CAKE score aggregation."""

import json
from pathlib import Path
from qualms.cake_score import compute_cake_score, CAKE_WEIGHTS


def test_compute_cake_score(tmp_path):
    # Setup mock runs for algorithms and vibe_coding
    algo_dir = tmp_path / "algo_run"
    algo_dir.mkdir()
    (algo_dir / "scores.json").write_text(
        json.dumps({
            "Model-1": {"score": 100},
            "Model-2": {"score": 50},
        })
    )

    vibe_dir = tmp_path / "vibe_run"
    vibe_dir.mkdir()
    (vibe_dir / "scores.json").write_text(
        json.dumps({
            "Model-1": {"score": 80},
            "Model-2": {"score": 60},
        })
    )

    domain_run_dirs = {
        "algorithms": [algo_dir],
        "vibe_coding": [vibe_dir],
    }

    # Use custom weights that sum to 1 for this test
    weights = {"algorithms": 0.6, "vibe_coding": 0.4}
    cake = compute_cake_score(domain_run_dirs, weights=weights)

    # Model-1: 0.6*100 + 0.4*80 = 92.0
    # Model-2: 0.6*50 + 0.4*60 = 54.0
    assert cake["Model-1"] == 92.0
    assert cake["Model-2"] == 54.0
    # Ensure sorted descending
    assert list(cake.keys()) == ["Model-1", "Model-2"]
