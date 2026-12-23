"""Click through the built site and save screenshots: python tests/site_check.py <built site> <folder for pictures>"""

import functools
import http.server
import sys
import threading
from urllib.parse import parse_qs, urlparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from playwright.sync_api import expect, sync_playwright

from qualms.votes import clean, decode

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=sys.argv[1])
handler.log_message = lambda *_: None
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
URL, shots = f"http://127.0.0.1:{server.server_port}/", Path(sys.argv[2])
shots.mkdir(exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    for name, size in {"desktop": (1440, 900), "phone": (390, 844)}.items():
        page = browser.new_page(viewport={"width": size[0], "height": size[1]})
        errors: list[str] = []
        page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
        page.goto(URL, wait_until="networkidle")
        page.screenshot(path=shots / f"{name}-home.png", full_page=True)
        page.locator(".pick").first.click()
        expect(page.locator("body")).to_have_class("open")
        expect(page.locator(".pick i").first).not_to_have_text("Keep this one")
        page.wait_for_timeout(400)
        page.screenshot(path=shots / f"{name}-home-picked.png")
        assert not errors, errors
        for run in page.locator("#runs a").evaluate_all("links => links.map(a => a.href)"):
            page.goto(run, wait_until="networkidle")
            expect(page.locator("#msg")).to_contain_text("which one would you keep?")
            assert page.locator("#run").input_value() in run
            page.wait_for_timeout(1500)
            slug = run.split("=")[1]
            page.screenshot(path=shots / f"{name}-{slug}.png", full_page=True)
            page.locator("#prompt summary").click()
            expect(page.locator("#prompt pre")).to_be_visible()
            expect(page.locator("#prompt pre")).not_to_be_empty()
            page.screenshot(path=shots / f"{name}-{slug}-prompt.png")
            page.locator("[data-vote=a]").click()
            expect(page.locator(".info strong")).to_have_count(2)
            page.screenshot(path=shots / f"{name}-{slug}-voted.png", full_page=True)
            page.locator("#many").click()
            page.wait_for_timeout(1000)
            sides = page.locator(".side").count()
            before = page.evaluate("JSON.parse(localStorage.getItem('qualms-votes-v1')).length")
            page.locator("[data-rank='1']").click()
            page.locator("[data-rank='0']").click()
            expect(page.locator("[data-rank='1']")).to_have_text("1st")
            expect(page.locator("[data-rank='0']")).to_have_text("2nd")
            page.locator("#rank").click()
            expect(page.locator(".info strong")).to_have_count(sides)
            assert page.evaluate("JSON.parse(localStorage.getItem('qualms-votes-v1')).length") > before
            page.screenshot(path=shots / f"{name}-{slug}-all.png", full_page=True)
            cut = page.evaluate("[...document.querySelectorAll('.bar button:not([hidden])')].filter(b => b.getBoundingClientRect().right > b.closest('.side').getBoundingClientRect().right).length")
            assert not cut, f"{name} {slug}: {cut} buttons run off the edge"
        page.evaluate("window.open = url => { window.sent = url }")
        page.locator("details:has(#send) summary").click()
        page.locator("#send").click()
        page.wait_for_function("window.sent")
        body = parse_qs(urlparse(page.evaluate("window.sent")).query)["body"][0]
        mine = page.evaluate("JSON.parse(localStorage.getItem('qualms-votes-v1'))")
        assert decode(body) == mine and len(clean(mine, Path("site"))) == len(mine)
        wide = page.evaluate("document.documentElement.scrollWidth - innerWidth")
        assert wide <= 0, f"{name}: page is {wide}px too wide"
    browser.close()
