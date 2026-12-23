#!/usr/bin/env python3
"""Render a job's builds on a GitHub machine: python render_remote.py results/<run>/out

Pushes the builds without a result to a temporary public branch, runs .github/workflows/render.yml on them and copies the
pictures and *.render.json files back. The model's reasoning is left out. Needs `gh`, signed in.
"""

import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from qualms.tasks import catalog  # noqa: E402


def sh(*command: str, cwd: pathlib.Path = ROOT) -> str:
    return subprocess.run(command, cwd=cwd, check=True, stdout=subprocess.PIPE, text=True).stdout.strip()


def pack(out: pathlib.Path, to: pathlib.Path) -> list[pathlib.Path]:
    """Copy what still needs rendering. Returns the builds, relative to `out`."""
    tasks, sent = catalog(), []
    for p in sorted(out.glob("gen/*/*")):
        if p.name.endswith(".render.json") or p.with_suffix(".render.json").exists():
            continue
        answer = p.suffix == ".json" and tasks[p.stem.rsplit("-", 1)[0]]["suite"] == "code"
        if p.suffix not in (".html", ".py") and not answer:
            continue
        rel = p.relative_to(out)
        (to / rel).parent.mkdir(parents=True, exist_ok=True)
        if answer:
            d = json.loads(p.read_text(encoding="utf-8"))
            (to / rel).write_text(json.dumps({k: d[k] for k in ("finish", "content")}), encoding="utf-8")
        else:
            shutil.copy(p, to / rel)
        sent.append(rel)
    return sent


def unpack(back: pathlib.Path, out: pathlib.Path, sent: list[pathlib.Path]) -> list[pathlib.Path]:
    """Copy results of the builds we sent, and nothing else. Returns the builds that got none."""
    missing = []
    for rel in sent:
        result = back / rel.with_suffix(".render.json")
        if not result.is_file():
            missing.append(rel)
            continue
        for n in range(3):
            if (shot := back / rel.with_name(f"{rel.stem}-{n}.png")).is_file():
                shutil.copy(shot, out / rel.parent)
        r = json.loads(result.read_text(encoding="utf-8"))
        (out / rel).with_suffix(".render.json").write_text(json.dumps(r, indent=1), encoding="utf-8")
        print("ok  " if r["ok"] else "FAIL", rel, "" if r["ok"] else str(r.get("errors") or r.get("log"))[-300:])
    return missing


def main(out: pathlib.Path) -> None:
    branch = f"render/{time.strftime('%Y%m%d-%H%M%S')}"
    with tempfile.TemporaryDirectory() as tmp:
        builds, back = pathlib.Path(tmp, "builds"), pathlib.Path(tmp, "back")
        builds.mkdir()
        sent = pack(out, builds)
        if not sent:
            print("nothing to render")
            return
        sh("git", "init", "-q", cwd=builds)
        sh("git", "add", "-A", cwd=builds)
        sh("git", "-c", "user.name=quantbench", "-c", "user.email=quantbench@localhost", "commit", "-qm", "Builds to render", cwd=builds)
        sh("git", "push", "-q", sh("git", "remote", "get-url", "origin"), f"HEAD:refs/heads/{branch}", cwd=builds)
        try:
            sh("gh", "workflow", "run", "render.yml", "--ref", "main", "-f", f"ref={branch}")
            find = ("gh", "run", "list", "-w", "render.yml", "--json", "databaseId,displayTitle", "-q", f'.[]|select(.displayTitle=="Render {branch}").databaseId')
            for _ in range(30):
                if run := sh(*find):
                    break
                time.sleep(2)
            else:
                raise SystemExit("the GitHub run did not show up")
            print(f"{len(sent)} builds, run {run}", flush=True)
            subprocess.run(["gh", "run", "watch", run, "--interval", "10"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
            sh("gh", "run", "download", run, "-n", "rendered", "-D", str(back / "gen"))  # the artifact starts below gen/
        finally:
            sh("git", "push", "-q", "origin", "--delete", branch)
        if missing := unpack(back, out, sent):
            raise SystemExit("no result for: " + ", ".join(map(str, missing)))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).resolve())
