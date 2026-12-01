"""Tests for qualms configuration loading, prompt-set resolution, and runner helpers."""

from pathlib import Path

import yaml

from qualms.config import (
    ModelConfig,
    PromptConfig,
    load_model_config,
    load_prompt,
    resolve_prompt_path,
)
from qualms.results import save_run
from qualms.runner import RunResult, _extract_code_blocks, _split_think_tags


def test_load_model_config():
    cfg_path = Path("model_configs/gpt_oss_120b_high.yaml")
    cfg = load_model_config(cfg_path)
    assert isinstance(cfg, ModelConfig)
    assert cfg.name == "GPT-OSS-120B-High"
    assert cfg.port == 8001
    assert cfg.base_url == "http://127.0.0.1:8001"
    assert cfg.safe_name == "gpt_oss_120b_high"
    assert not cfg.is_external_endpoint


def test_from_endpoint_and_env_key(monkeypatch):
    monkeypatch.setenv("TEST_QUALMS_KEY", "secret-token")
    cfg = ModelConfig.from_endpoint(
        model_id="qwen38-flash-next-plat",
        base_url="http://127.0.0.1:8080/",
        api_key_env="TEST_QUALMS_KEY",
    )
    assert cfg.base_url == "http://127.0.0.1:8080"
    assert cfg.is_external_endpoint
    assert cfg.resolved_api_key == "secret-token"


def test_load_prompt_txt():
    prompt_path = Path("benchmarks/cakebench/prompts/bouncing_balls.txt")
    p = load_prompt(prompt_path)
    assert isinstance(p, PromptConfig)
    assert p.name == "Bouncing Balls"
    assert "bouncing" in p.user_prompt.lower()
    assert p.eval_type == "human"
    assert p.temperature == 0.7


def test_all_benchmark_prompt_sets_resolve():
    prompt_sets = [
        *sorted(Path("benchmarks/cakebench/prompt_sets").glob("*.yaml")),
        Path("benchmarks/crtbench/prompt_set.yaml"),
    ]
    assert len(prompt_sets) >= 6
    for ps in prompt_sets:
        data = yaml.safe_load(ps.read_text())
        entries = data.get("prompts", [])
        assert entries, f"Empty prompt set: {ps}"
        for entry in entries:
            resolved = resolve_prompt_path(entry, ps)
            assert resolved.exists(), f"Missing prompt {entry} referenced by {ps}"


def test_load_prompt_yaml(tmp_path):
    custom_yaml = tmp_path / "sample_prompt.yaml"
    custom_yaml.write_text(
        "name: Custom Test\n"
        "user_prompt: Solve 2+2\n"
        "eval_type: auto\n"
        "temperature: 0.0\n"
        "expected_output: ['4']\n"
    )
    p = load_prompt(custom_yaml)
    assert p.name == "Custom Test"
    assert p.eval_type == "auto"
    assert p.temperature == 0.0
    assert p.expected_output == ["4"]


def test_html_extraction_and_think_split():
    raw = "<think>planning canvas loop</think>\nHere is the game:\n```html\n<!DOCTYPE html><html><body>OK</body></html>\n```"
    reasoning, cleaned = _split_think_tags(raw)
    assert reasoning == "planning canvas loop"
    assert "<think>" not in cleaned
    html = _extract_code_blocks(cleaned, language="html")
    assert html == "<!DOCTYPE html><html><body>OK</body></html>"


def test_save_run_writes_reasoning_and_html(tmp_path):
    res = RunResult(
        model_name="qwen38-flash-next-plat",
        prompt_name="Super Mario",
        raw_output="raw",
        code_output="<!DOCTYPE html><html></html>",
        reasoning_output="step 1: jump arc",
        code_extension="html",
    )
    run_dir = save_run([res], "Super Mario", output_dir=tmp_path, run_id="mario_test")
    model_dir = run_dir / "qwen38_flash_next_plat"
    assert (model_dir / "thinking.md").read_text() == "step 1: jump arc"
    assert (model_dir / "output.html").read_text() == "<!DOCTYPE html><html></html>"
