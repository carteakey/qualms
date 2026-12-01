"""Leaderboard generator — render markdown and image leaderboards from CAKE scores."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .cake_score import CAKE_WEIGHTS, compute_cake_score

log = logging.getLogger(__name__)


def render_markdown_leaderboard(
    cake_scores: dict[str, float],
    domain_scores: Optional[dict[str, dict[str, float]]] = None,
    output_path: Optional[Path] = None,
    version: str = "0.1",
) -> str:
    """Render a markdown leaderboard table from CAKE scores.

    Args:
        cake_scores: {model_name: cake_score} (sorted descending).
        domain_scores: Optional {domain: {model: score}} for per-domain columns.
        output_path: If given, write the markdown to this file.
        version: Benchmark version string.

    Returns:
        The rendered markdown string.
    """
    domains = list(CAKE_WEIGHTS.keys())
    domain_labels = {
        "algorithms": "Algos",
        "vibe_coding": "Vibe",
        "debugging": "Debug",
        "ml_from_scratch": "ML",
    }

    lines = [
        f"# 🍰 CAKEbench v{version} Leaderboard",
        f"",
        f"_Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}_",
        f"",
    ]

    # Header
    has_domains = bool(domain_scores)
    if has_domains:
        header = "| Rank | Model | CAKE Score | " + " | ".join(domain_labels.get(d, d) for d in domains) + " |"
        sep = "|------|-------|------------|" + "--------|" * len(domains)
    else:
        header = "| Rank | Model | CAKE Score |"
        sep = "|------|-------|------------|"  

    lines.append(header)
    lines.append(sep)

    for rank, (model, score) in enumerate(cake_scores.items(), start=1):
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"{rank}.")
        if has_domains:
            domain_cols = " | ".join(
                f"{domain_scores.get(d, {}).get(model, '—'):.0f}" if isinstance(domain_scores.get(d, {}).get(model), float) else "—"
                for d in domains
            )
            lines.append(f"| {medal} | {model} | **{score:.1f}** | {domain_cols} |")
        else:
            lines.append(f"| {medal} | {model} | **{score:.1f}** |")

    lines.append("")
    lines.append("**Weights:** " + ", ".join(f"{domain_labels.get(d,d)} {int(w*100)}%" for d, w in CAKE_WEIGHTS.items()))

    md = "\n".join(lines) + "\n"

    if output_path:
        output_path.write_text(md)
        log.info("Markdown leaderboard saved to %s", output_path)

    return md


def render_image_leaderboard(
    cake_scores: dict[str, float],
    output_path: Path,
    version: str = "0.1",
) -> Path:
    """Render a styled leaderboard as a PNG image.

    Args:
        cake_scores: {model_name: cake_score} (sorted descending).
        output_path: Where to save the PNG.
        version: Benchmark version string for title.

    Returns:
        The output_path.
    """
    models = list(cake_scores.keys())
    scores = list(cake_scores.values())

    fig, ax = plt.subplots(figsize=(10, max(3, 1.2 * len(models))))
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#16213e")

    colors = ["#f39800", "#c0c0c0", "#cd7f32"] + ["#4a90d9"] * len(models)
    bars = ax.barh(
        range(len(models)),
        scores,
        color=colors[: len(models)],
        edgecolor="white",
        linewidth=0.5,
        height=0.6,
    )

    ax.set_yticks(range(len(models)))
    ax.set_yticklabels(models, color="#e0e0e0", fontsize=12)
    ax.set_xlabel("CAKE Score", color="#e0e0e0", fontsize=12)
    ax.set_xlim(0, 105)
    ax.invert_yaxis()
    ax.tick_params(colors="#e0e0e0")
    ax.spines[:].set_color("#2a2a4a")
    ax.grid(axis="x", color="#2a2a4a", alpha=0.5, linestyle="--")

    for bar, score in zip(bars, scores):
        ax.text(
            score + 1, bar.get_y() + bar.get_height() / 2,
            f"{score:.1f}",
            va="center", color="#e0e0e0", fontsize=11, fontweight="bold",
        )

    ax.set_title(
        f"CAKEbench v{version} Leaderboard",
        color="#f39800", fontsize=15, fontweight="bold", pad=15,
    )

    plt.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    log.info("Image leaderboard saved to %s", output_path)
    return output_path
