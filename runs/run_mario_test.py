#!/usr/bin/env python3
import json
import os
import re
import sys
import time
import urllib.request

API_URL = "http://127.0.0.1:8080/v1/chat/completions"
API_KEY = "l3ms-615d796a0853c66da3d5e59be648e4a0203f5d8267f8a0b4"
MODEL = "qwen38-flash-next"

PROMPT_PATH = "/home/kchauhan/repos/qualms/prompts/super_mario.txt"
with open(PROMPT_PATH, "r") as f:
    prompt_text = f.read().strip()

print(f"[*] Target Model: {MODEL} (Gold non-MTP variant, 64k ctx)")
print(f"[*] Prompt: {prompt_text}")
print(f"[*] Sampling Profile: Thinking Mode (temp=1.0, top_p=0.95, top_k=20)")
print(f"[*] Reasoning Effort: MEDIUM (supported levels in Jinja template: xhigh, medium, low)")
print(f"[*] Constraints: No max_tokens bound, no reasoning_budget bound")
print(f"[*] Sending request to {API_URL}...")

payload = {
    "model": MODEL,
    "messages": [
        {"role": "user", "content": prompt_text}
    ],
    "temperature": 1.0,
    "top_p": 0.95,
    "top_k": 20,
    "reasoning_effort": "medium",
    "stream": True,
}

req = urllib.request.Request(
    API_URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}",
    },
)

t_start = time.time()
t_first = None

reasoning_tokens = 0
content_tokens = 0

reasoning_text = []
content_text = []

try:
    with urllib.request.urlopen(req, timeout=3600) as response:
        print("[*] Connected! Waiting for tokens / model launch...")
        for line in response:
            line = line.decode("utf-8").strip()
            if not line:
                continue
            if line.startswith("data: "):
                data_str = line[6:]
                if data_str == "[DONE]":
                    break
                try:
                    data = json.loads(data_str)
                except Exception:
                    continue

                if t_first is None:
                    t_first = time.time()
                    print(f"[*] First token received in {t_first - t_start:.2f}s")

                delta = data.get("choices", [{}])[0].get("delta", {})
                
                # Check for reasoning content
                reasoning = delta.get("reasoning_content") or delta.get("thinking")
                if reasoning:
                    reasoning_tokens += 1
                    reasoning_text.append(reasoning)
                    if reasoning_tokens % 50 == 0:
                        elapsed = time.time() - t_first
                        speed = reasoning_tokens / elapsed if elapsed > 0 else 0
                        print(f"[Thinking: {reasoning_tokens} tokens | Speed: {speed:.1f} t/s]", flush=True)

                # Check for regular content
                content = delta.get("content")
                if content:
                    content_tokens += 1
                    content_text.append(content)
                    if content_tokens % 50 == 0:
                        elapsed = time.time() - t_first
                        total_tok = reasoning_tokens + content_tokens
                        speed = total_tok / elapsed if elapsed > 0 else 0
                        print(f"[Content: {content_tokens} tokens | Total: {total_tok} | Speed: {speed:.1f} t/s]", flush=True)

except Exception as e:
    print(f"[!] Error during request: {e}", file=sys.stderr)
    sys.exit(1)

t_end = time.time()
total_time = t_end - t_start
gen_time = (t_end - t_first) if t_first else 0
total_tokens = reasoning_tokens + content_tokens
speed = total_tokens / gen_time if gen_time > 0 else 0

full_reasoning = "".join(reasoning_text)
full_content = "".join(content_text)

out_dir = "/home/kchauhan/repos/qualms/runs/mario_effort_medium"
os.makedirs(out_dir, exist_ok=True)

with open(f"{out_dir}/thinking.md", "w") as f:
    f.write(full_reasoning)

with open(f"{out_dir}/response.md", "w") as f:
    f.write(full_content)

# Extract code block if present
code_blocks = re.findall(r"```([a-zA-Z0-9_-]*)\n(.*?)```", full_content, re.DOTALL)
saved_files = []
if code_blocks:
    for idx, (lang, code) in enumerate(code_blocks):
        lang = lang.lower() or "txt"
        ext = "html" if "html" in lang else ("py" if "python" in lang or "py" in lang else ("js" if "javascript" in lang or "js" in lang else lang))
        fname = f"{out_dir}/mario_code_{idx+1}.{ext}" if len(code_blocks) > 1 else f"{out_dir}/mario.{ext}"
        with open(fname, "w") as f:
            f.write(code)
        saved_files.append(fname)
        print(f"[*] Extracted code to: {fname} (lang: {lang})")
else:
    # If no code block, save whole content as mario.txt/html
    fname = f"{out_dir}/mario_raw.txt"
    with open(fname, "w") as f:
        f.write(full_content)
    saved_files.append(fname)

summary = {
    "model": MODEL,
    "context_window": "65536 (64k)",
    "sampling_profile": {
        "temperature": 1.0,
        "top_p": 0.95,
        "top_k": 20,
        "reasoning_effort": "medium"
    },
    "max_tokens": "unbounded",
    "reasoning_budget": "unbounded",
    "total_time_s": total_time,
    "gen_time_s": gen_time,
    "reasoning_tokens": reasoning_tokens,
    "content_tokens": content_tokens,
    "total_tokens": total_tokens,
    "tokens_per_sec": speed,
    "saved_files": saved_files,
}

with open(f"{out_dir}/summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print("\n" + "="*50)
print(f"[*] Generation Complete!")
print(f"[*] Total Time: {total_time:.2f}s (TTFT: {t_first - t_start:.2f}s, Gen: {gen_time:.2f}s)")
print(f"[*] Reasoning tokens: {reasoning_tokens} | Content tokens: {content_tokens} | Total: {total_tokens}")
print(f"[*] Generation speed: {speed:.2f} tokens/s")
print(f"[*] Results saved to {out_dir}")
print("="*50)
