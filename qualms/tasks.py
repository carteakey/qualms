"""The task library: tasks/<suite>/<id>.txt or .yaml, with titles and credits in tasks/catalog.yaml."""

import re
from pathlib import Path
from typing import Any

import yaml

TASKS = Path(__file__).resolve().parent.parent / "tasks"


def catalog() -> dict[str, dict[str, Any]]:
    """Every task by id, with its suite."""
    suites = yaml.safe_load((TASKS / "catalog.yaml").read_text(encoding="utf-8"))
    return {i: {"suite": suite, **t} for suite, tasks in suites.items() for i, t in tasks.items()}


def load(task: str) -> dict[str, Any]:
    """What a runner needs for one task: suite, prompt, system prompt and, for code, its test."""
    entry = catalog()[task]
    folder = TASKS / entry["suite"]
    out: dict[str, Any] = {"suite": entry["suite"]}
    if (folder / f"{task}.txt").is_file():
        out["prompt"] = (folder / f"{task}.txt").read_text(encoding="utf-8")
    else:
        d = yaml.safe_load((folder / f"{task}.yaml").read_text(encoding="utf-8"))
        out |= {"prompt": d["user_prompt"], "system": d.get("system_prompt")}
        out |= {"harness": d.get("test_harness", ""), "expected": d.get("expected_output") or []}
    if "system" in entry:
        out["system"] = (folder / f"{entry['system']}.txt").read_text(encoding="utf-8")
    return {k: v for k, v in out.items() if v}


def sent(task: str) -> str:
    """Everything the model is told: the system prompt, if any, a blank line, then the prompt. Results store this text's hash."""
    t = load(task)
    return "\n\n".join(t[k] for k in ("system", "prompt") if k in t)


def check_text(task: dict[str, Any], text: str) -> dict[str, bool]:
    """Checks a text answer can fail on its own. Most answers have none and are read by a person."""
    checks = {}
    if "must" in task:
        checks["answer"] = bool(re.search(task["must"], text))
    if "must_not" in task:
        checks["rule"] = bool(text.strip()) and not re.search(task["must_not"], text)
    return checks
