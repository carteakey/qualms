"""Tests for leaderboard generation."""

from pathlib import Path
from qualms.leaderboard import render_markdown_leaderboard, render_image_leaderboard


def test_render_markdown_leaderboard(tmp_path):
    cake_scores = {
        "GPT-OSS-120B": 88.5,
        "Qwen3-Coder-Next": 82.0,
    }
    out_file = tmp_path / "LEADERBOARD.md"
    md = render_markdown_leaderboard(cake_scores, output_path=out_file)

    assert "CAKEbench" in md
    assert "GPT-OSS-120B" in md
    assert "88.5" in md
    assert out_file.exists()


def test_render_image_leaderboard(tmp_path):
    cake_scores = {
        "GPT-OSS-120B": 88.5,
        "Qwen3-Coder-Next": 82.0,
    }
    out_file = tmp_path / "leaderboard.png"
    result_path = render_image_leaderboard(cake_scores, output_path=out_file)

    assert result_path.exists()
    assert result_path.stat().st_size > 0
