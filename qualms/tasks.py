"""The task library: tasks/<suite>/<id>.txt or .yaml, with titles and credits in tasks/catalog.yaml."""

from pathlib import Path
from typing import Any

import yaml

TASKS = Path(__file__).resolve().parent.parent / "tasks"


def catalog() -> dict[str, dict[str, Any]]:
    """Every task by id, with its suite."""
    suites = yaml.safe_load((TASKS / "catalog.yaml").read_text(encoding="utf-8"))
    return {i: {"suite": suite, **t} for suite, tasks in suites.items() for i, t in tasks.items()}
