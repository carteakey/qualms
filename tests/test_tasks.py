"""The task library: files, catalog and published results agree."""

import hashlib
import json
from pathlib import Path

from qualms.scorer import found
from qualms.tasks import TASKS, catalog, check_text, load


def test_catalog_matches_the_files() -> None:
    files = {p.stem: p.parent.name for s in ("build", "code", "reasoning", "writing") for p in (TASKS / s).iterdir()}
    systems = {t["system"] for t in catalog().values() if "system" in t}
    assert {i: t["suite"] for i, t in catalog().items()} == {i: s for i, s in files.items() if i not in systems}
    assert systems <= set(files)


def test_published_prompt_hashes_still_match() -> None:
    checked = 0
    for path in Path("site/data").glob("*.json"):
        for s in json.loads(path.read_text())["samples"]:
            if s["prompt_sha"]:
                task = load(s["task"])  # newer runs hash the system prompt too
                texts = (task["prompt"], "\n\n".join(task[k] for k in ("system", "prompt") if k in task))
                assert s["prompt_sha"] in [hashlib.sha256(t.encode()).hexdigest()[:12] for t in texts], s["id"]
                checked += 1
    assert checked


def test_every_task_loads_and_its_checks_compile():
    for name, entry in catalog().items():
        task = load(name)
        assert task["prompt"].strip() and task["suite"] == entry["suite"]
        assert check_text(entry, "") in ({}, {"answer": False}, {"rule": False})
    assert load("prose_ttl")["system"].startswith("You write blog prose")


def test_rod_cutting_wants_the_number_itself():
    pattern = load("rod_cutting")["expected"][0]
    assert [found(pattern, x) for x in ("Maximum profit: 10", "10.0\n", "100", "10.5", "210")] == [True, True, False, False, False]
