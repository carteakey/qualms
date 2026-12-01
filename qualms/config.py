"""Model and prompt configuration."""

from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class ModelConfig:
    """Configuration for an OpenAI-compatible model endpoint (or optional local llama-server)."""

    name: str
    alias: str
    model_path: str = ""
    port: int = 8001
    api_key: str = ""
    api_key_env: Optional[str] = None
    endpoint_url: Optional[str] = None
    server_binary: str = "./vendor/llama.cpp/build/bin/llama-server"
    host: str = "0.0.0.0"

    # Extra llama-server CLI flags (key→value, or key→True for flags)
    server_args: dict = field(default_factory=dict)

    # Environment variables to set before launching
    env: dict = field(default_factory=lambda: {
        "LLAMA_SET_ROWS": "1",
        "GGML_CUDA_GRAPH_OPT": "1",
    })

    # CPU affinity (taskset mask), e.g. "0-11"
    taskset_cpus: Optional[str] = "0-11"

    @property
    def base_url(self) -> str:
        if self.endpoint_url:
            return self.endpoint_url.rstrip("/")
        return f"http://127.0.0.1:{self.port}"

    @property
    def is_external_endpoint(self) -> bool:
        """True when targeting an already-running endpoint (e.g. llama-swap or cloud API)."""
        return bool(self.endpoint_url) or not bool(self.model_path)

    @property
    def resolved_api_key(self) -> str:
        if self.api_key:
            return self.api_key
        if self.api_key_env:
            return os.environ.get(self.api_key_env, "")
        return ""

    @property
    def safe_name(self) -> str:
        """Filesystem-safe version of the model name."""
        return self.name.lower().replace(" ", "_").replace("/", "_").replace("-", "_")

    @classmethod
    def from_endpoint(
        cls,
        model_id: str,
        base_url: str,
        api_key: str = "",
        api_key_env: Optional[str] = None,
        name: Optional[str] = None,
    ) -> "ModelConfig":
        """Build a ModelConfig targeting an OpenAI-compatible endpoint (such as llama-swap)."""
        return cls(
            name=name or model_id,
            alias=model_id,
            model_path="",
            endpoint_url=base_url.rstrip("/"),
            api_key=api_key,
            api_key_env=api_key_env,
        )


@dataclass
class PromptConfig:
    """A prompt to send to models."""

    name: str
    user_prompt: str
    system_prompt: str = "You are a helpful assistant. Respond only with the requested code, no explanations."
    eval_type: str = "human"          # "human" or "auto"
    language: str = "python"          # "python" or "html"
    extract_code: bool = True         # try to extract code blocks from response
    # Temperature for generation (0.0 = deterministic, good for auto-eval prompts)
    temperature: float = 0.7

    # Auto-scoring fields (only used when eval_type == "auto")
    # List of substrings that must all appear in stdout for a passing score.
    expected_output: list = field(default_factory=list)
    # Extra Python code appended to extracted code before the scoring run.
    # Use this to provide a consistent test invocation the scorer can rely on.
    test_harness: str = ""


def load_model_config(path: str | Path) -> ModelConfig:
    """Load a ModelConfig from a YAML file."""
    path = Path(path)
    with open(path) as f:
        data = yaml.safe_load(f)
    return ModelConfig(**data)


def load_prompt(path: str | Path) -> PromptConfig:
    """Load a PromptConfig from a .txt or .yaml file.

    If .txt, the file contents become the user_prompt with the filename
    (minus extension) used as the name.
    If .yaml, all PromptConfig fields can be specified.
    """
    path = Path(path)

    if path.suffix in (".yaml", ".yml"):
        with open(path) as f:
            data = yaml.safe_load(f)
        return PromptConfig(**data)

    # Plain text: entire file is the prompt
    text = path.read_text().strip()
    name = path.stem.replace("_", " ").replace("-", " ").title()
    return PromptConfig(name=name, user_prompt=text)


def resolve_prompt_path(prompt_entry: str, prompt_set_path: str | Path) -> Path:
    """Resolve a prompt path declared inside a prompt-set YAML.

    Search order:
    1. Exact path as given (if absolute or exists relative to CWD)
    2. Relative to the prompt-set file's directory
    3. Relative to the prompt-set file's parent package directory
       (e.g. benchmarks/cakebench/prompt_sets/algorithms.yaml -> benchmarks/cakebench/prompts/...)
    """
    candidate = Path(prompt_entry)
    if candidate.is_absolute() or candidate.exists():
        return candidate

    ps_path = Path(prompt_set_path).resolve()
    for base in (ps_path.parent, ps_path.parent.parent):
        resolved = base / candidate
        if resolved.exists():
            return resolved

    return candidate
