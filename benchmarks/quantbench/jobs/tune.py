#!/usr/bin/env python3
"""Colab job: find the fastest llama-server settings for one model on this GPU. python3 tune.py tune.json

Each arm starts the server, sends one build prompt per slot and writes `tokens` tokens per slot. Results go to
/content/out/tune.jsonl: total tokens per second, draft acceptance and peak VRAM. Settings that change what the model
would pick (KV type, sampling) do not belong here.

tune.json: {"files": {"model": [repo, file], "draft": [repo, file]}, "prompt": text, "sampling": {}, "tokens": 400,
            "arms": [{"label", "slots", "slot_ctx", "args": ["-md", "{draft}", ...]}]}
"""
import concurrent.futures as cf, json, os, pathlib, subprocess, sys, threading, time, urllib.request

S = json.load(open(sys.argv[1])); OUT = pathlib.Path("/content/out"); BIN = pathlib.Path("/content/bin"); URL = "http://127.0.0.1:18089"
os.environ.setdefault("HF_XET_HIGH_PERFORMANCE", "1")
BIN.mkdir(exist_ok=True); subprocess.run(["tar", "-xzf", "llama-bin.tgz", "-C", str(BIN)], check=True)
from huggingface_hub import hf_hub_download
F = {k: hf_hub_download(r, f, local_dir=f"/content/w/{k}") for k, (r, f) in S["files"].items()}
smi = lambda q: subprocess.run(["nvidia-smi", f"--query-gpu={q}", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
print(smi("name,memory.total"), os.cpu_count(), "vCPU", flush=True)


def ask(i):
    b = {"messages": [{"role": "user", "content": S["prompt"]}], "seed": i + 1, "max_tokens": S["tokens"], **S["sampling"]}
    r = urllib.request.urlopen(urllib.request.Request(URL + "/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=600)
    return json.load(r)["timings"]


for a in S["arms"]:
    t0 = time.time(); log = OUT / f"server-{a['label']}.log"; row = {"arm": a["label"]}; use = []; stop = threading.Event()
    srv = subprocess.Popen([str(BIN / "llama-server"), "-m", F["model"], "-c", str(a["slots"] * a["slot_ctx"]), "-np", str(a["slots"]), "-ngl", "99", "-fa", "on", "--jinja",
                            "--host", "127.0.0.1", "--port", "18089", "-b", "2048", "-ub", "512", *[x.format(**F) for x in a.get("args", [])]], stdout=open(log, "w"), stderr=subprocess.STDOUT)
    def watch():
        while not stop.wait(1): use.append([int(x) for x in smi("memory.used,utilization.gpu").split(",")])
    threading.Thread(target=watch, daemon=True).start()
    try:
        while True:
            if srv.poll() is not None or time.time() - t0 > 180: raise RuntimeError(log.read_text(errors="replace")[-700:])
            try: urllib.request.urlopen(URL + "/health", timeout=3); break
            except OSError: time.sleep(1)
        with cf.ThreadPoolExecutor(a["slots"]) as ex: t = list(ex.map(ask, range(a["slots"])))
        row |= {"tps_total": round(sum(x["predicted_per_second"] for x in t), 1), "tps_each": [round(x["predicted_per_second"], 1) for x in t]}
        if any(x.get("draft_n") for x in t): row["draft_accepted"] = round(sum(x.get("draft_n_accepted", 0) for x in t) / sum(x.get("draft_n", 0) for x in t), 2)
    except Exception as e: row["error"] = repr(e)[-900:]
    finally:
        srv.terminate()
        try: srv.wait(20)
        except subprocess.TimeoutExpired: srv.kill()
        stop.set()
    row |= {"peak_vram_mib": max((u[0] for u in use), default=0), "gpu_busy": max((u[1] for u in use), default=0), "sec": round(time.time() - t0)}
    with open(OUT / "tune.jsonl", "a") as f: f.write(json.dumps(row) + "\n")
    print(row, flush=True)
