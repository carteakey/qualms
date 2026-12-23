"""Assemble the published site: python -m qualms.site [out_dir]   (default _pages)"""

import hashlib
import json
import shutil
import sys
from pathlib import Path

from .records import problems
from .tasks import catalog, sent

ROOT = Path(__file__).resolve().parent.parent
PARTS = {
    "crtbench": ["index.html", "data.json", "games", "previews"],
    "l3msbench": ["index.html", "runs"],
}


def build(out: Path) -> list[str]:
    """Build into `out`, which is replaced. Returns problems found in the published runs."""
    if out.exists():
        if any(out.iterdir()) and not (out / ".nojekyll").is_file():
            raise SystemExit(f"{out} exists and is not a built site; refusing to replace it")
        shutil.rmtree(out)
    shutil.copytree(ROOT / "site", out)
    (out / ".nojekyll").touch()
    for name, items in PARTS.items():
        (out / name).mkdir()
        for item in items:
            src = ROOT / "benchmarks" / name / item
            (shutil.copytree if src.is_dir() else shutil.copy)(src, out / name / item)
    runs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((out / "data").glob("*.json"))]
    index = [{k: r[k] for k in ("id", "title", "date", "machine")} for r in runs]
    index.sort(key=lambda r: r["date"], reverse=True)
    (out / "data" / "index.json").write_text(json.dumps(index), encoding="utf-8")
    (out / "data" / "tasks.json").write_text(json.dumps({i: {**t, "prompt": sent(i)} for i, t in catalog().items()}), encoding="utf-8")
    votes = sorted((out / "votes").glob("*.json"))
    every = [v for p in votes for v in json.loads(p.read_text(encoding="utf-8"))]
    (out / "data" / "votes.json").write_text(json.dumps({"people": len(votes), "votes": every}), encoding="utf-8")
    changed = {(r["id"], s["task"]) for r in runs for s in r["samples"]
               if s["prompt_sha"] and s["prompt_sha"] != hashlib.sha256(sent(s["task"]).encode()).hexdigest()[:12]}
    return [f"{r['id']}: {p}" for r in runs for p in problems(r, out)] + [f"{r}: the prompt of {t} changed since this run" for r, t in sorted(changed)]


if __name__ == "__main__":
    found = build(Path(sys.argv[1] if len(sys.argv) > 1 else "_pages"))
    print("\n".join(found) or "site built, no problems")
    sys.exit(bool(found))
