#!/usr/bin/env python3
"""Colab job: run one model at full precision, then its quants, on the same GPU and engine.

  python3 quant_tiers.py spec.json        (cwd holds llama-bin.tgz, the corpus and the prompt files)

Per tier: download -> token-level score against the first tier (llama-perplexity KLD, f16 KV; -ub shifts
KLD, so every tier uses the same one) -> build prompts through llama-server -> delete the weights. Everything lands in /content/out as it is
produced, so a stopped job still returns finished work. No tier starts after `deadline_min`.

spec: {"model", "corpus", "ctx", "chunks", "extra_args": [], "deadline_min", "sampling": {},
       "slot_ctx", "slots", "gen_min", "prompts": {task id: {"suite", "prompt", "system", "harness", "expected"}} (from qualms.tasks.load),
       "draft_args": [] (used by tiers with a "draft": [repo, file]),
       "score": false to skip the token-level score, "gen_ub": server micro-batch (default 2048), "min_vram_gib",
       "tiers": [{"label", "repo", "file" (regex on the full repo path), "todo": [[prompt name, sample number], ...]}]}
"""
import concurrent.futures as cf, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time, urllib.request

T0 = time.time()
S = json.load(open(sys.argv[1]))
os.environ.setdefault("HF_XET_HIGH_PERFORMANCE", "1")   # before huggingface_hub is imported
OUT = pathlib.Path("/content/out"); BIN = pathlib.Path("/content/bin"); BASE = "/content/ref.kld"
EXTRA = S.get("extra_args", [])
PORT = "18089"; URL = f"http://127.0.0.1:{PORT}"      # Colab itself listens on 8080


def say(*a): print(f"[{(time.time() - T0) / 60:5.1f}m]", *a, flush=True)
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()
def row(**r):
    with open(OUT / "rows.jsonl", "a") as f: f.write(json.dumps({"model": S["model"], **r}) + "\n")
    say({k: v for k, v in r.items() if k != "files"})


def vram_peak(stop, box):
    while not stop.wait(1):
        try: box[0] = max(box[0], int(sh("nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits")))
        except ValueError: pass


def fetch(t):
    from huggingface_hub import HfApi, hf_hub_download
    info = HfApi().model_info(t["repo"], files_metadata=True)
    fs = sorted((f.rfilename, f.size) for f in info.siblings if re.search(t["file"], f.rfilename))
    assert fs, f"no file matches {t['file']} in {t['repo']}"
    gb = sum(s for _, s in fs) / 1e9; free = shutil.disk_usage("/content").free / 1e9
    assert free > gb + 5, f"needs {gb:.0f} GB disk, {free:.0f} free"
    t1 = time.time()
    paths = [hf_hub_download(t["repo"], f, revision=info.sha, local_dir=f"/content/w/{t['label']}") for f, _ in fs]
    row(tier=t["label"], stage="fetch", repo=t["repo"], revision=info.sha, files=[f for f, _ in fs], gb=round(gb, 2), sec=round(time.time() - t1))
    if t.get("draft"): t["draft_path"] = hf_hub_download(*t["draft"], local_dir=f"/content/w/{t['label']}")
    return paths[0]


def run_code(code, task):
    """Run a model's Python with its test. This VM is thrown away afterwards; the code gets no network."""
    with tempfile.TemporaryDirectory() as d:
        pathlib.Path(d, "a.py").write_text(code + "\n\n" + task.get("harness", ""))
        try: r = subprocess.run(["unshare", "-n", sys.executable, "a.py"], cwd=d, capture_output=True, text=True, errors="replace", timeout=60, env={"PATH": "/usr/bin:/bin", "HOME": d, "MPLBACKEND": "Agg"})
        except subprocess.TimeoutExpired: return {"runs": False}, "stopped after 60 s"
    checks = {"runs": r.returncode == 0}
    if task.get("expected"):                             # no expected output: running is all we can claim
        checks["correct"] = checks["runs"] and all(bool(re.search(e[3:], r.stdout)) if e.startswith("re:") else e in r.stdout for e in task["expected"])
    return checks, (r.stdout + r.stderr)[-2000:]


def score(t, m, arm, ref=False):
    log = OUT / f"kld-{arm}.log"; t1 = time.time()
    c = [str(BIN / "llama-perplexity"), "-m", m, "-c", str(S["ctx"]), "-b", str(S["ctx"]), "-ub", str(S.get("ub", 512)), "-ngl", "99", "-fa", "on",
         "-ctk", "f16", "-ctv", "f16", "--chunks", str(S["chunks"]), "--kl-divergence-base", BASE, *EXTRA]
    c += ["-f", S["corpus"]] if ref else ["--kl-divergence"]
    rc = subprocess.run(c, stdout=open(log, "w"), stderr=subprocess.STDOUT, timeout=1500).returncode
    x = log.read_text(errors="replace")
    g = lambda p: (lambda k: float(k[1]) if k else None)(re.search(p, x))
    row(tier=t["label"], stage="ref" if ref else "kld", arm=arm, rc=rc, sec=round(time.time() - t1),
        ppl=g(r"Final estimate: PPL = ([\d.]+)") if ref else g(r"Mean PPL\(Q\)\s*:\s*([\d.]+)"),
        kld_mean=g(r"Mean +KLD: +([-\d.]+)"), kld_p99=g(r"99\.0% +KLD: +([-\d.]+)"), top1_agree=g(r"Same top p: +([\d.]+)"))
    if rc: say(x[-1500:]); raise RuntimeError(f"{arm} failed")


def ask(t, name, i, stop_at):
    task = S["prompts"][name]
    b = {"messages": [{"role": r, "content": task[k]} for r, k in (("system", "system"), ("user", "prompt")) if task.get(k)], "stream": True, "seed": i + 1,
         "stream_options": {"include_usage": True}, **S["sampling"]}
    d = {"tier": t["label"], "prompt": name, "sample": i, "reasoning": "", "content": "", "finish": None}; t1 = time.time()
    try:
        r = urllib.request.urlopen(urllib.request.Request(URL + "/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=300)
        for l in r:
            if time.time() > stop_at: d["finish"] = "wall_limit"; break
            if not l.startswith(b"data: ") or b"[DONE]" in l: continue
            j = json.loads(l[6:])
            if j.get("timings"): d["timings"] = j["timings"]
            if j.get("usage"): d["usage"] = j["usage"]
            for c in j.get("choices", []):
                d["reasoning"] += c["delta"].get("reasoning_content") or ""; d["content"] += c["delta"].get("content") or ""
                d["finish"] = c.get("finish_reason") or d["finish"]
    except Exception as e: d["error"] = repr(e)
    d["sec"] = round(time.time() - t1, 1)
    p = OUT / "gen" / t["label"]; p.mkdir(parents=True, exist_ok=True); extra = {}
    k = re.findall(r"```\w*[ \t]*\n(.*?)```", d["content"], re.S)
    page = max(k, key=len) if k else d["content"]
    ext = "py" if re.search(r"^\s*import bpy|^\s*import .*\bbpy\b", page, re.M) else "html"
    if task["suite"] == "build":
        if page.strip(): (p / f"{name}-{i}.{ext}").write_text(page)
        extra["closed"] = "</html>" in page.lower() if ext == "html" else bool(k)
    elif task["suite"] == "code" and d["finish"] == "stop":
        py = re.findall(r"```(?:python|py)[ \t]*\n(.*?)```", d["content"], re.S)
        if py: extra["checks"], d["test_log"] = run_code(max(py, key=len), task)
    (p / f"{name}-{i}.json").write_text(json.dumps(d))
    row(tier=t["label"], stage="gen", prompt=name, sample=i, finish=d["finish"], error=d.get("error"), sec=d["sec"],
        tokens=(d.get("usage") or {}).get("completion_tokens"), tps=round((d.get("timings") or {}).get("predicted_per_second") or 0, 1),
        drafted=bool(t.get("draft_path")), **extra)


def generate(t, m):
    n = S["slots"]; t1 = time.time()
    srv = subprocess.Popen([str(BIN / "llama-server"), "-m", m, "-c", str(S["slot_ctx"] * n), "-np", str(n), "-ngl", "99", "-fa", "on", "--jinja", "--no-warmup",
                            "-ctk", "f16", "-ctv", "f16", "-b", "2048", "-ub", str(S.get("gen_ub", 2048)),
                            "--host", "127.0.0.1", "--port", PORT, *EXTRA, *S.get("server_args", []),
                            *(["-md", t["draft_path"], "-ngld", "99", *S.get("draft_args", [])] if t.get("draft_path") else [])], stdout=open(OUT / f"server-{t['label']}.log", "w"), stderr=subprocess.STDOUT)
    stop, box = threading.Event(), [0]; threading.Thread(target=vram_peak, args=(stop, box), daemon=True).start()
    try:
        while True:
            if srv.poll() is not None: raise RuntimeError("server did not start: " + (OUT / f"server-{t['label']}.log").read_text(errors="replace")[-1500:])
            try: urllib.request.urlopen(URL + "/health", timeout=3); break
            except Exception:
                if time.time() - t1 > 600: raise RuntimeError("server not ready after 10 minutes")
                time.sleep(2)
        load = round(time.time() - t1); stop_at = min(time.time() + S["gen_min"] * 60, T0 + (S["deadline_min"] + 10) * 60)
        jobs = t["todo"]
        with cf.ThreadPoolExecutor(n) as ex: list(ex.map(lambda j: ask(t, *j, stop_at), jobs))
    finally:
        srv.terminate()
        try: srv.wait(30)
        except subprocess.TimeoutExpired: srv.kill()
        stop.set()
    row(tier=t["label"], stage="serve", load_sec=load, slots=n, slot_ctx=S["slot_ctx"], peak_vram_mib=box[0])


BIN.mkdir(exist_ok=True); subprocess.run(["tar", "-xzf", "llama-bin.tgz", "-C", str(BIN)], check=True)
host = {"gpu": sh("nvidia-smi --query-gpu=name,memory.total,driver_version,compute_cap --format=csv,noheader"), "vcpu": os.cpu_count(),
        "ram_gib": round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30), "disk_free_gb": round(shutil.disk_usage("/content").free / 1e9),
        "llama_cpp": (BIN / "COMMIT").read_text().strip()}
(OUT / "host.json").write_text(json.dumps(host, indent=1)); (OUT / "spec.json").write_text(json.dumps(S, indent=1)); say(host)
(OUT / "prompts").mkdir(exist_ok=True)
for k, p in S["prompts"].items():                                      # results carry the exact prompts
    (OUT / "prompts" / f"{k}.txt").write_text("\n\n".join(p[x] for x in ("system", "prompt") if p.get(x)))
vram = int(host["gpu"].split(",")[1].split()[0]) / 1024          # an A100 comes with 40 or 80 GB
if vram < S.get("min_vram_gib", 0): say(f"needs {S['min_vram_gib']} GiB of VRAM, this GPU has {vram:.0f}"); sys.exit(1)
bad = 0; pool = cf.ThreadPoolExecutor(1); early = {}   # fetches the next tier while the GPU is busy
for i, t in enumerate(S["tiers"]):
    if (time.time() - T0) / 60 > S["deadline_min"]: say("deadline: skipping", t["label"]); bad = 1; continue
    try:
        m = early.pop(i).result() if i in early else fetch(t)
        if i + 1 < len(S["tiers"]): early[i + 1] = pool.submit(fetch, S["tiers"][i + 1])
        if S.get("score", True):
            if i == 0: score(t, m, f"{t['label']}-ref", ref=True)
            score(t, m, t["label"])        # tier 0 against itself = noise floor
        if t.get("todo"): generate(t, m)
    except Exception as e:
        bad = 1; row(tier=t["label"], stage="error", error=repr(e)[-1500:])
        if i == 0 and S.get("score", True): break                   # without the reference the other tiers mean nothing
    shutil.rmtree(f"/content/w/{t['label']}", ignore_errors=True)
sys.stdout.flush(); os._exit(bad)          # do not wait for a download nobody needs
