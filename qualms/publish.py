"""Put a finished quantbench run on the site: python -m qualms.publish results/<run>/out <run-id> "<title>" <YYYY-MM-DD>

Copies the pages, scripts and pictures to site/runs/<run-id>/ and writes site/data/<run-id>.json. Raw replies and logs stay
in results/. Render the builds first (benchmarks/quantbench/render.py), or they will have no pictures.
"""

import json
import shutil
import sys
from pathlib import Path

from .records import Json, from_quantbench, problems

ROOT = Path(__file__).resolve().parent.parent


def publish(out: Path, site: Path, run_id: str, title: str, date: str) -> Json:
    url = f"runs/{run_id}"
    run = from_quantbench(out, ROOT / "benchmarks", url, {"id": run_id, "title": title, "date": date})
    dest = site / url
    if dest.exists():
        raise SystemExit(f"{dest} already exists; remove it first to publish this run again")
    for f in sorted(out.glob("gen/*/*")):
        if f.suffix in (".html", ".py", ".png"):
            target = dest / f.relative_to(out)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, target)
    if found := problems(run, site):
        shutil.rmtree(dest, ignore_errors=True)  # ours: it did not exist before this call
        raise SystemExit("\n".join(found))
    (site / "data").mkdir(parents=True, exist_ok=True)
    (site / "data" / f"{run_id}.json").write_text(json.dumps(run, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return run


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    done = publish(Path(sys.argv[1]), ROOT / "site", *sys.argv[2:])
    bare = [s["id"] for s in done["samples"] if not s["shots"]]
    print(f"{len(done['samples'])} samples published", f"without a picture: {', '.join(bare)}" if bare else "", sep="\n")
