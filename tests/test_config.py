"""Tests for qualms configuration loading."""

from pathlib import Path
import pytest
from qualms.config import load_model_config, load_prompt, ModelConfig, PromptConfig


def test_load_model_config():
    cfg_path = Path("model_configs/gpt_oss_120b_high.yaml")
    cfg = load_model_config(cfg_path)
    assert isinstance(cfg, ModelConfig)
    assert cfg.name == "GPT-OSS-120B-High"
    assert cfg.port == 8001
    assert cfg.base_url == "http://127.0.0.1:8001"
    assert cfg.safe_name == "gpt_oss_120b_high"


def test_load_prompt_txt():
    prompt_path = Path("prompts/bouncing_balls.txt")
    p = load_prompt(prompt_path)
    assert isinstance(p, PromptConfig)
    assert p.name == "Bouncing Balls"
    assert "bouncing" in p.user_prompt.lower()
    assert p.eval_type == "human"
    assert p.temperature == 0.7


def test_load_prompt_yaml():
    algo_prompts = list(Path("prompt_sets").glob("*.yaml"))
    assert len(algo_prompts) > 0
    # Also test custom YAML prompt if present
    custom_yaml = Path("tests/sample_prompt.yaml")
    custom_yaml.parent.mkdir(exist_ok=True)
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
    custom_yaml.unlink(missing_ok=True)
