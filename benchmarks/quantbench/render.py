#!/usr/bin/env python3
"""Turn a quantbench job's builds into pictures, next to each build: python render.py results/<run>/out

  *.html  opened in headless Chromium, 3 screenshots (needs playwright). Only public script CDNs are reachable.
  *.py    run in headless Blender inside bwrap: no network, no home folder, no environment, memory and time limits.

Builds are untrusted model output. A build that fails keeps its error in <name>.render.json and gets no picture; nothing
is retried or repaired. Finished builds are skipped, so an interrupted run can be repeated.
"""

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlparse

BLENDER = pathlib.Path(os.environ.get("BLENDER", shutil.which("blender") or "blender")).resolve()
CPUS = os.environ.get("RENDER_CPUS", "8")
CDNS = {"cdn.jsdelivr.net", "unpkg.com", "cdnjs.cloudflare.com", "threejs.org", "esm.sh", "fonts.googleapis.com", "fonts.gstatic.com"}
PAGE = "http://build.test/"


def blender(script: pathlib.Path, png: pathlib.Path) -> dict:
    with tempfile.TemporaryDirectory(dir=script.parent) as tmp:
        shutil.copy(script, pathlib.Path(tmp, "script.py"))
        box = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv"]
        for d in ("/usr", "/etc/fonts", "/etc/ld.so.cache"):
            box += ["--ro-bind-try", d, d]
        for d in ("lib", "lib64", "bin", "sbin"):
            box += ["--symlink", f"usr/{d}", f"/{d}"]
        box += ["--ro-bind", str(BLENDER.parent), "/blender", "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
                "--bind", tmp, "/work", "--chdir", "/work", "--setenv", "HOME", "/tmp", "--setenv", "PATH", "/usr/bin",
                "--setenv", "OUT_PNG", "/work/out.png", "--setenv", "OUT_BLEND", "/work/out.blend",
                "/blender/blender", "--background", "--factory-startup", "--threads", CPUS,
                "--python-exit-code", "3", "--python", "script.py"]
        limit = ["systemd-run", "--user", "--scope", "--quiet", "-p", "MemoryMax=10G", "-p", "MemorySwapMax=0", "nice", "-n", "19"]
        try:
            r = subprocess.run(limit + box, capture_output=True, text=True, errors="replace", timeout=1200, check=False)
            code, log = r.returncode, r.stdout + r.stderr
        except subprocess.TimeoutExpired:
            code, log = 124, "stopped after 20 minutes"
        out = pathlib.Path(tmp, "out.png")
        made = out.is_file() and not out.is_symlink()
        if made:
            shutil.copy(out, png)
    return {"ok": made and code == 0, "exit": code, "log": log[-2000:]}


def web(browser, page_file: pathlib.Path, stem: str) -> dict:
    errors: list[str] = []
    blocked: list[str] = []
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})

    def route(r) -> None:
        if r.request.url == PAGE:
            r.fulfill(body=page_file.read_text(encoding="utf-8"), content_type="text/html; charset=utf-8")
        elif r.request.url.startswith(("data:", "blob:")) or urlparse(r.request.url).hostname in CDNS:
            r.continue_()
        else:
            blocked.append(r.request.url[:200])
            r.abort()

    ctx.route("**/*", route)
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)[:300]))
    shots = 0
    try:
        page.goto(PAGE, wait_until="load", timeout=60000)
        for wait in (3000, 5000, 8000):
            page.wait_for_timeout(wait)
            page.screenshot(path=page_file.with_name(f"{stem}-{shots}.png"), timeout=60000)
            shots += 1
    except Exception as e:  # noqa: BLE001  a page that hangs is a result, not a crash of this script
        errors.append(repr(e)[:300])
    ctx.close()
    return {"ok": shots == 3 and not errors, "errors": errors[:10], "blocked": blocked[:10]}


def main(out: pathlib.Path) -> None:
    todo = [p for p in sorted(out.glob("gen/*/*")) if p.suffix in (".html", ".py") and not p.with_suffix(".render.json").exists()]
    pages, scripts = [p for p in todo if p.suffix == ".html"], [p for p in todo if p.suffix == ".py"]

    def done(p: pathlib.Path, r: dict) -> None:
        p.with_suffix(".render.json").write_text(json.dumps(r, indent=1))
        print("ok  " if r["ok"] else "FAIL", p.relative_to(out), "" if r["ok"] else str(r.get("errors") or r.get("log"))[-300:], flush=True)

    if pages:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"), args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
            for p in pages:
                done(p, web(b, p, p.stem))
            b.close()
    for p in scripts:
        done(p, blender(p, p.with_name(f"{p.stem}-0.png")))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]).resolve())
