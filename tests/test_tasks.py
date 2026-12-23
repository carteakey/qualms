"""The task library: files, catalog and published results agree."""

import hashlib
import json
from pathlib import Path

from qualms.tasks import TASKS, catalog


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
                text = (TASKS / s["suite"] / f"{s['task']}.txt").read_bytes()
                assert hashlib.sha256(text).hexdigest()[:12] == s["prompt_sha"], s["id"]
                checked += 1
    assert checked
