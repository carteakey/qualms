"""CAKE score aggregation — compute weighted scores across prompt-set domains."""

import json
import logging
from pathlib import Path
from typing import Optional

log = logging.getLogger(__name__)

# Default domain weights (must sum to 1.0)
CAKE_WEIGHTS: dict[str, float] = {
    "algorithms": 0.35,
    "vibe_coding": 0.25,
    "debugging": 0.20,
    "ml_from_scratch": 0.20,
}


def _load_scores(run_dir: Path) -> dict[str, int]:
    """Load per-model scores from a run directory's scores.json.

    Returns {model_name: score} or empty dict if no scores.json.
    """
    scores_path = run_dir / "scores.json"
    if not scores_path.exists():
        return {}
    data = json.loads(scores_path.read_text())
    return {model: v["score"] for model, v in data.items()}


def compute_cake_score(
    domain_run_dirs: dict[str, list[Path]],
    weights: Optional[dict[str, float]] = None,
) -> dict[str, float]:
    """Compute a weighted CAKE score for each model across domains.

    Args:
        domain_run_dirs: Mapping of domain name → list of run directories
            for that domain (one entry per prompt in the domain).
        weights: Domain weights dict. Defaults to CAKE_WEIGHTS.

    Returns:
        {model_name: cake_score (0-100)} sorted descending by score.
    """
    weights = weights or CAKE_WEIGHTS

    # Collect per-domain average scores per model
    # domain_scores: {domain: {model: avg_score}}
    domain_scores: dict[str, dict[str, float]] = {}

    for domain, run_dirs in domain_run_dirs.items():
        model_totals: dict[str, list[int]] = {}
        for run_dir in run_dirs:
            per_model = _load_scores(run_dir)
            for model, score in per_model.items():
                model_totals.setdefault(model, []).append(score)

        domain_scores[domain] = {
            model: sum(scores) / len(scores)
            for model, scores in model_totals.items()
        }

    # Compute weighted CAKE score
    all_models: set[str] = set()
    for ds in domain_scores.values():
        all_models |= set(ds.keys())

    cake: dict[str, float] = {}
    for model in all_models:
        total_weight = 0.0
        weighted_sum = 0.0
        for domain, w in weights.items():
            if domain in domain_scores and model in domain_scores[domain]:
                weighted_sum += w * domain_scores[domain][model]
                total_weight += w
        if total_weight > 0:
            cake[model] = round(weighted_sum / total_weight, 1)
        else:
            cake[model] = 0.0

    return dict(sorted(cake.items(), key=lambda kv: kv[1], reverse=True))


def aggregate_from_results_dir(
    results_dir: Path,
    prompt_set_map: dict[str, str],
    weights: Optional[dict[str, float]] = None,
) -> dict[str, float]:
    """High-level helper: scan a results directory and aggregate CAKE scores.

    Args:
        results_dir: Path to the results/ directory.
        prompt_set_map: Maps run directory name prefixes to domain names.
            e.g. {"bouncing_balls": "vibe_coding", "fibonacci": "algorithms"}
        weights: Optional custom domain weights.

    Returns:
        {model_name: cake_score} sorted descending.
    """
    domain_run_dirs: dict[str, list[Path]] = {}

    for run_dir in sorted(results_dir.iterdir()):
        if not run_dir.is_dir():
            continue
        for prefix, domain in prompt_set_map.items():
            if run_dir.name.startswith(prefix):
                domain_run_dirs.setdefault(domain, []).append(run_dir)
                break

    return compute_cake_score(domain_run_dirs, weights=weights)
