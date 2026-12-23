"""The shared run format: one JSON file per published run, read by the site.

run     {schema, id, title, date, machine, note, models: {id: {name, stack}}, samples: [...], fidelity: [...]}
sample  {id, model, task, suite, n, prompt_sha, kind: web|image|text, output, shots, text, tokens, sec, tps, finish, checks}

`output` and `shots` are paths on the published site. Every sample a run produced is listed, failures included.
"""

import hashlib
import json
from pathlib import Path
from typing import Any

from .tasks import catalog, check_text

SCHEMA = 1
Json = dict[str, Any]


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _shots(run: Path, prefix: str, url: str) -> list[str]:
    folder = (run / prefix).parent
    return [f"{url}/{p.relative_to(run)}" for p in sorted(folder.glob(Path(prefix).name + "-*.png"))]


def from_l3msbench(raw: Path, published: Path, url: str, meta: Json) -> Json:
    """Convert an l3msbench run. `raw` holds the per-sample JSON, `published` the games and screenshots."""
    samples: list[Json] = []
    for path in sorted(raw.glob("*/*/*.json")):
        model, task_dir = path.parts[-3], path.parts[-2]
        if task_dir not in ("game_spec", "game_open", "prose"):
            continue
        d = _load(path)
        stats, web = d.get("stats") or {}, task_dir != "prose"
        html = d.get("html")
        runtime = d.get("runtime") or {}
        samples.append({
            "id": f"{model}/{path.stem}",
            "model": model,
            "task": d["case"],
            "suite": "build" if web else "writing",
            "n": int(path.stem.rsplit("-", 1)[1]),
            "prompt_sha": d.get("prompt_sha"),
            "kind": "web" if web else "text",
            "output": f"{url}/{html}" if html and (published / html).is_file() else None,
            "shots": _shots(published, d["shots"], url) if d.get("shots") else [],
            "text": None if web else d.get("text"),
            "tokens": stats.get("completion_tokens"),
            "sec": stats.get("elapsed_s"),
            "tps": stats.get("tg"),
            "finish": stats.get("finish_reason"),
            "error": d.get("error"),
            "checks": {k: v for k, v in runtime.items() if isinstance(v, bool)},
        })
    return {"schema": SCHEMA, **meta, "samples": samples, "fidelity": []}


def from_quantbench(out: Path, url: str, meta: Json) -> Json:
    """Convert a quantbench job's output folder, which holds a copy of the prompts it used."""
    spec, host = _load(out / "spec.json"), _load(out / "host.json")
    hosts = _load(out / "hosts.json") if (out / "hosts.json").is_file() else {}  # a campaign's tiers ran on different GPUs
    lines = (out / "rows.jsonl").read_text(encoding="utf-8").splitlines()
    rows = [json.loads(line) for line in lines if line]
    tasks = catalog()
    drafted = {r["tier"] for r in rows if r.get("drafted")}
    files = {r["tier"]: r for r in rows if r["stage"] == "fetch"}
    models = {
        t["label"]: {
            "name": f"{spec['model']} {t['label']}",
            "stack": "llama.cpp {}, f16 KV, {}".format(
                hosts.get(t["label"], host)["llama_cpp"][:7], hosts.get(t["label"], host)["gpu"].split(",")[0]
            ) + (", with drafter" if t["label"] in drafted else ""),
            "repo": t["repo"],
            "revision": files.get(t["label"], {}).get("revision"),
            "gb": files.get(t["label"], {}).get("gb"),
        }
        for t in spec["tiers"]
    }
    samples: list[Json] = []
    for r in (r for r in rows if r["stage"] == "gen"):
        stem = f"gen/{r['tier']}/{r['prompt']}-{r['sample']}"
        page, rendered = out / f"{stem}.html", out / f"{stem}.render.json"
        prompt = (out / "prompts" / f"{r['prompt']}.txt").read_bytes()
        suite = tasks[r["prompt"]]["suite"]
        kind = "text" if suite != "build" else "web" if page.is_file() else "image"
        text = _load(out / f"{stem}.json")["content"] if kind == "text" else None
        checks = {"closed": bool(r["closed"])} if "closed" in r else {}
        checks |= check_text(tasks[r["prompt"]], text) if text is not None else {}
        if rendered.is_file():
            result = _load(rendered)
            checks |= result.get("checks") or {"renders": result["ok"]}
        samples.append({
            "id": f"{r['tier']}/{r['prompt']}-{r['sample']}",
            "model": r["tier"],
            "task": r["prompt"],
            "suite": suite,
            "n": r["sample"],
            "prompt_sha": hashlib.sha256(prompt).hexdigest()[:12],
            "kind": kind,
            "output": f"{url}/{stem}.html" if kind == "web" else None,
            "shots": _shots(out, stem, url),
            "text": text,
            "tokens": r.get("tokens"),
            "sec": r.get("sec"),
            "tps": r.get("tps"),
            "finish": r.get("finish"),
            "error": r.get("error"),
            "checks": checks,
        })
    keys = ("tier", "arm", "ppl", "kld_mean", "kld_p99", "top1_agree")
    fidelity = [{k: r.get(k) for k in keys} for r in rows if r["stage"] in ("ref", "kld") and not r["rc"]]
    return {"schema": SCHEMA, "machine": host["gpu"], **meta, "models": models, "samples": samples, "fidelity": fidelity}


def problems(run: Json, site: Path | None = None) -> list[str]:
    """What stops a run from being published. With `site`, also check that its files exist there."""
    bad = [f"missing {k}" for k in ("id", "title", "date", "machine", "models") if not run.get(k)]
    seen: set[str] = set()
    for s in run["samples"]:
        if s["id"] in seen:
            bad.append(f"duplicate sample {s['id']}")
        seen.add(s["id"])
        if s["model"] not in run["models"]:
            bad.append(f"{s['id']}: unknown model")
        for path in [s["output"], *s["shots"]] if site else []:
            if path and not (site / path).is_file():
                bad.append(f"{s['id']}: missing file {path}")
    return bad
