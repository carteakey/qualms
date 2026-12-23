#!/usr/bin/env python3
"""Work through a list of Colab jobs over hours or days, on whichever listed GPU Google grants.

  python campaign.py run <name>...    keep going until everything is done, the budget is spent or --until passes. Several
                                      campaigns share one queue, first name first
  python campaign.py status <name>    what is done, what is left, CU spent
  python campaign.py collect <name>   merge finished work into results/campaigns/<name>/out, for render.py and qualms.publish

A campaign is campaigns/<name>.json, on top of the settings in campaigns/base.json. Its units are small on purpose: a lost
VM costs one unit at most. Finished samples are never run again, so stop and rerun it whenever you like. One VM at a time. Colab access is l3ms' run-job.sh (L3MS_ROOT).
"""

import argparse
import datetime
import fcntl
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from qualms.tasks import load

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RESULTS = pathlib.Path(os.environ.get("QB_RESULTS", ROOT / "results"))
RUNNER = pathlib.Path(os.environ.get("QB_RUNNER", pathlib.Path(os.environ.get("L3MS_ROOT", "~/repos/l3ms")).expanduser() / "maintenance/colab/run-job.sh"))
NO_CAPACITY, LOST_CONTACT, MAX_ATTEMPTS, MIN_CU = 3, 4, 3, 0.3
SETTINGS = ("model", "corpus", "ctx", "chunks", "sampling", "slots", "slot_ctx", "gen_min", "gen_ub", "deadline_min", "extra_args", "server_args", "draft_args")


def lines(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x] if path.is_file() else []


class Campaign:
    def __init__(self, path):
        self.spec = json.loads((HERE / "campaigns/base.json").read_text(encoding="utf-8")) | json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        self.dir = RESULTS / "campaigns" / pathlib.Path(path).stem
        self.units = {u["id"]: u for u in self.spec["units"]}

    def ledger(self): return lines(self.dir / "ledger.jsonl")
    def spent(self): return self.spec.get("spent_before", 0) + sum(r["cu"] for r in self.ledger())
    def attempts(self, uid): return sorted((self.dir / uid).glob("*/out"), key=lambda p: int(p.parent.name))
    def rows(self, uid): return [r for out in self.attempts(uid) for r in lines(out / "rows.jsonl")]

    def todo(self, u):
        """The unit's tiers with the samples still missing, and whether its token-level score is still missing."""
        rows = self.rows(u["id"])
        have = {(r["tier"], r["prompt"], r["sample"]) for r in rows if r["stage"] == "gen" and r["finish"] in ("stop", "length")}
        scored = {r["tier"] for r in rows if r["stage"] == "kld" and not r["rc"]}
        tiers = [{**t, "todo": [[p, i] for i in range(t.get("first", 0), t.get("first", 0) + t.get("n", 0)) for p in u.get("prompts", self.spec["prompts"]) if (t["label"], p, i) not in have]} for t in u["tiers"]]
        score = u.get("score", False) and not scored >= {t["label"] for t in tiers}
        return (tiers if score else [t for t in tiers if t["todo"]]), score

    def left(self, u): return u["max_cu"] - sum(r["cu"] for r in self.ledger() if r["unit"] == u["id"])     # one cap for all attempts
    def failed(self, uid): return self.left(self.units[uid]) < MIN_CU or sum(r["unit"] == uid and r["rc"] != LOST_CONTACT for r in self.ledger()) >= MAX_ATTEMPTS
    def pending(self): return [u for u in self.units.values() if self.todo(u)[0] and not self.failed(u["id"])]

    def package(self, gpu):
        p = self.spec["packages"].get(gpu)
        return ROOT / p if p and (ROOT / p).is_file() else None

    def bundle(self, u, gpu, dest):
        tiers, score = self.todo(u)
        spec = {k: self.spec[k] for k in SETTINGS if k in self.spec}
        spec |= self.spec.get("gpu_settings", {}).get(gpu, {}) | u.get("settings", {})
        spec |= {"score": score, "tiers": tiers, "prompts": {k: load(k) for t in tiers for k, _ in t["todo"]}}
        with tempfile.TemporaryDirectory() as tmp, tarfile.open(dest, "w:gz") as tar:
            f = pathlib.Path(tmp, "spec.json"); f.write_text(json.dumps(spec, indent=1))
            tar.add(f, "spec.json"); tar.add(HERE / "jobs/quant_tiers.py", "quant_tiers.py"); tar.add(HERE / spec["corpus"], spec["corpus"])
            tar.add(self.package(gpu), "llama-bin.tgz")
        return spec

    def attempt(self, u, gpu, cap):
        n = 1 + max([int(p.name) for p in (self.dir / u["id"]).glob("[0-9]*")], default=0)
        dest = self.dir / u["id"] / str(n); dest.mkdir(parents=True)
        with tempfile.TemporaryDirectory() as tmp:
            b = pathlib.Path(tmp, "job.tgz"); spec = self.bundle(u, gpu, b)
            env = {**os.environ, "COLAB_TRIES": "1", "COLAB_HIGH_MEM": str(int(gpu in self.spec.get("high_mem", []))), "COLAB_MAX_CU": f"{cap:.2f}", "COLAB_JOB_TIMEOUT": str(spec["deadline_min"] * 60 + 1200)}
            with open(dest / "runner.log", "w", encoding="utf-8") as log:
                rc = subprocess.run([RUNNER, self.spec["account"], gpu, b, "python3 quant_tiers.py spec.json", dest], env=env, stdout=log, stderr=subprocess.STDOUT, check=False).returncode
        text = (dest / "runner.log").read_text(encoding="utf-8")
        if rc == NO_CAPACITY: shutil.rmtree(dest); return rc
        cost = re.findall(r"^Spent ~([\d.]+) CU", text, re.M)
        row = {"ts": datetime.datetime.now().isoformat(timespec="seconds"), "unit": u["id"], "gpu": gpu, "attempt": n, "rc": rc,
               "cu": float(cost[-1]) if cost else cap}      # unknown cost counts as the whole cap
        with open(self.dir / "ledger.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps(row) + "\n")
        print(row, flush=True)
        if "may still be billing" in text: sys.exit("A VM may still be billing. Check it before going on: see " + str(dest / "runner.log"))
        return rc

    def step(self, until, refused):
        """Run the first job a GPU is granted for. Returns "ran", "refused", "stopped" (nothing here can go on) or "time is up"."""
        options, too_dear = 0, []
        for u in self.pending():
            cap = min(self.left(u), self.spec["budget_cu"] - self.spent())
            if cap < u.get("min_cu", MIN_CU): too_dear.append(u["id"]); continue
            for gpu in u["gpus"]:
                if time.time() >= until: return "time is up"
                if not self.package(gpu): continue
                options += 1
                if gpu in refused: continue      # once per round is enough
                if self.attempt(u, gpu, cap) != NO_CAPACITY: return "ran"
                refused.add(gpu); print(f"{time.strftime('%T')} {gpu} refused", flush=True)
        if not options and too_dear: print(f"{self.dir.name}: {self.spent():.2f} of {self.spec['budget_cu']} CU spent, not enough left for {', '.join(too_dear)}")
        elif not options and self.pending(): sys.exit(f"{self.dir.name}: no llama.cpp package for any GPU the remaining units can use")
        return "refused" if options else "stopped"

    def gave_up(self): return any(self.failed(k) and self.todo(u)[0] for k, u in self.units.items())

    def status(self):
        for k, u in self.units.items():
            tiers, score = self.todo(u); left = sum(len(t["todo"]) for t in tiers)
            state = "done" if not tiers else "gave up" if self.failed(k) else "to do"
            print(f"{state:8} {k:16} {'/'.join(u['gpus']):10} {left} samples left{', score left' if score else ''}")
        print(f"{self.spent():.2f} of {self.spec['budget_cu']} CU used")

    def collect(self):
        out = self.dir / "out"; keep, hosts = {}, {}
        for k in self.units:
            for a in self.attempts(k):
                host = json.loads((a / "host.json").read_text(encoding="utf-8")) if (a / "host.json").is_file() else None
                for r in lines(a / "rows.jsonl"):
                    if r["stage"] == "gen" and not r["finish"] or r["stage"] == "error" or r.get("rc"): continue
                    key = (r["stage"], r["tier"], r.get("arm"), r.get("prompt"), r.get("sample"))
                    if r.get("finish") == "wall_limit" and key in keep: continue     # shown only if no attempt finished
                    keep[key] = r
                    if r["stage"] == "gen": hosts[r["tier"]] = host
                    for f in [*a.glob(f"gen/{r['tier']}/{r['prompt']}-{r['sample']}.*"), a / f"prompts/{r['prompt']}.txt"] if r["stage"] == "gen" else ():
                        d = out / f.relative_to(a); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(f, d)
        if not hosts: sys.exit("nothing finished yet")
        made = {t["label"]: t for u in self.units.values() for t in u["tiers"] if t["label"] in hosts}
        (out / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in keep.values()), encoding="utf-8")
        (out / "spec.json").write_text(json.dumps({"model": self.spec["model"], "sampling": self.spec["sampling"], "tiers": list(made.values())}, indent=1), encoding="utf-8")
        (out / "hosts.json").write_text(json.dumps(hosts, indent=1), encoding="utf-8")
        (out / "host.json").write_text(json.dumps({**next(iter(hosts.values())), "gpu": "Colab " + ", ".join(sorted({h["gpu"].split(",")[0] for h in hosts.values()}))}), encoding="utf-8")
        print(out)


def run(campaigns, until, wait):
    """Work through the campaigns in order of priority. A later one gets a turn whenever the earlier ones are refused."""
    (RESULTS / "campaigns").mkdir(parents=True, exist_ok=True)
    lock = open(RESULTS / "campaigns/.lock", "w")
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError: sys.exit("another campaign is running")
    active = list(campaigns)
    while active:
        refused, result = set(), None
        for c in list(active):
            c.dir.mkdir(parents=True, exist_ok=True)
            result = c.step(until, refused)
            if result == "stopped": active.remove(c)
            if result in ("ran", "time is up"): break      # after a job, look at the first campaign again
        if result == "time is up": print(result); return 0
        if result != "ran" and active: time.sleep(max(0, min(wait, until - time.time())))
    for c in campaigns: c.status()
    return int(any(c.gave_up() for c in campaigns))


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("action", choices=("run", "status", "collect")); a.add_argument("name", nargs="+")
    a.add_argument("--until", help="stop starting jobs at this time, e.g. 2026-12-23T08:00"); a.add_argument("--wait", type=int, default=300, help="seconds between rounds of refusals")
    x = a.parse_args(); found = [Campaign(HERE / "campaigns" / f"{n}.json") for n in x.name]
    if x.action == "run": sys.exit(run(found, datetime.datetime.fromisoformat(x.until).timestamp() if x.until else float("inf"), x.wait))
    for c in found: print(f"== {c.dir.name}"); getattr(c, x.action)()
