"""Send prompts to models and collect results + performance metrics."""

import logging
import re
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

import requests

from .config import ModelConfig, PromptConfig

log = logging.getLogger(__name__)


@dataclass
class RunResult:
    """Result of running a single prompt against a single model."""

    model_name: str
    prompt_name: str
    raw_output: str
    code_output: Optional[str] = None
    reasoning_output: Optional[str] = None
    code_extension: str = "py"

    # Token counts
    prompt_tokens: int = 0
    completion_tokens: int = 0

    # Performance (tokens / second)
    prompt_tk_s: float = 0.0
    gen_tk_s: float = 0.0

    # Wall-clock
    total_time_s: float = 0.0

    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def _split_think_tags(text: str) -> tuple[Optional[str], str]:
    """Extract inline <think>...</think> blocks if a server embeds reasoning in content."""
    matches = re.findall(r"<think>(.*?)</think>", text, re.DOTALL)
    if not matches:
        return None, text
    reasoning = "\n\n".join(m.strip() for m in matches if m.strip())
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    return reasoning or None, cleaned


def _extract_code_blocks(text: str, language: str = "python") -> Optional[str]:
    """Extract fenced code blocks (Python or self-contained HTML) from text."""
    if language == "html":
        fenced = re.findall(r"```(?:html)?\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
        if fenced:
            return max((m.strip() for m in fenced), key=len)
        doc = re.search(r"(<!DOCTYPE\s+html.*?</html>|<html\b.*?</html>)", text, re.DOTALL | re.IGNORECASE)
        if doc:
            return doc.group(1).strip()
        return None

    pattern = r"```(?:python)?\s*\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)
    if matches:
        return "\n\n".join(m.strip() for m in matches)
    return None


def run_prompt(
    model: ModelConfig,
    prompt: PromptConfig,
    max_tokens: int = 16384,
    timeout: float = 1800,
) -> RunResult:
    """Send a prompt to the model's OpenAI-compatible API and collect results.

    Uses /v1/chat/completions (non-streaming), captures reasoning_content when
    present, and reads back usage + llama-style timings fields.
    """
    base = model.base_url.rstrip("/")
    url = f"{base}/chat/completions" if base.endswith("/v1") else f"{base}/v1/chat/completions"

    messages = []
    if prompt.system_prompt:
        messages.append({"role": "system", "content": prompt.system_prompt})
    messages.append({"role": "user", "content": prompt.user_prompt})

    payload = {
        "model": model.alias,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": prompt.temperature,
        "stream": False,
    }

    headers = {"Content-Type": "application/json"}
    api_key = model.resolved_api_key
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    log.info("Sending prompt '%s' to %s (%s) …", prompt.name, model.name, url)

    t0 = time.monotonic()
    resp = requests.post(url, json=payload, headers=headers, timeout=timeout)
    wall_time = time.monotonic() - t0
    resp.raise_for_status()

    data = resp.json()

    # Extract content + reasoning (reasoning_content or inline <think> tags)
    message = data["choices"][0]["message"]
    raw_output = message.get("content") or ""
    reasoning_output = message.get("reasoning_content") or message.get("reasoning") or None
    content_for_code = raw_output
    if not reasoning_output and "<think>" in raw_output:
        reasoning_output, content_for_code = _split_think_tags(raw_output)

    # Extract code if requested
    code_extension = "html" if prompt.language == "html" else "py"
    code_output = None
    if prompt.extract_code:
        code_output = _extract_code_blocks(content_for_code, language=prompt.language)

    # Usage stats
    usage = data.get("usage", {})
    prompt_tokens = usage.get("prompt_tokens", 0)
    completion_tokens = usage.get("completion_tokens", 0)

    # llama.cpp / Strata timings (may be in usage or top-level)
    timings = data.get("timings", usage.get("timings", {}))
    prompt_tk_s = timings.get("prompt_per_second", 0.0)
    gen_tk_s = timings.get("predicted_per_second", 0.0)

    # Fallback: compute from wall time if timings unavailable
    if gen_tk_s == 0.0 and completion_tokens > 0 and wall_time > 0:
        gen_tk_s = completion_tokens / wall_time

    result = RunResult(
        model_name=model.name,
        prompt_name=prompt.name,
        raw_output=raw_output,
        code_output=code_output,
        reasoning_output=reasoning_output,
        code_extension=code_extension,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        prompt_tk_s=round(prompt_tk_s, 2),
        gen_tk_s=round(gen_tk_s, 2),
        total_time_s=round(wall_time, 2),
    )

    log.info(
        "Done: %s → %d tokens in %.1fs (%.1f tk/s gen, %.1f tk/s prompt)",
        model.name,
        completion_tokens,
        wall_time,
        gen_tk_s,
        prompt_tk_s,
    )

    return result
