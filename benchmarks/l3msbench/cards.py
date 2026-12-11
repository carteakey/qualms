#!/usr/bin/env python3
"""cards: build a model-card comparison page from an l3msbench run.

usage: python3 benchmarks/l3msbench/cards.py OUT [--notes cards.json] [--html model-cards.html]

Measured figures (agent, prose, prefill, needles, games, load time) come from OUT/summary.json,
which `l3msbench.py grade` writes. The judgement comes from a notes file you write by hand, by
default OUT/cards.json, because a pass count can't tell you what a model is for:

{
  "headline": "Qwen4 is the daily driver. Inkling's games are smaller but they parse.",
  "lede": "...", "status": "...", "source": "...",
  "models": {
    "qwen4-35b-a3b": {"name": "Qwen4-35B-A3B", "short": "Qwen4", "icon": "grid", "color": "#d6127e",
                      "stack": "Strata 0.1.74 · UD-Q4_K_XL · MTP --spec 3", "role": "Daily driver",
                      "speed": {"value": "121", "label": "t/s decode", "num": 121},
                      "strong": ["..."], "watch": ["..."], "use": "...",
                      "stat_notes": {"Agent cases": "first-attempt miss was a mock bug"}}
  },
  "exclude": ["qwen4-35b-a3b-loop"],
  "notes": [{"title": "Qwen4's one agent miss is suspect.", "text": "..."}],
  "extra_rows": [{"label": "Mario features attempted", "unit": "of 17, earlier runs", "max": 17,
                  "values": {"qwen4-35b-a3b": [8, "8"]}}]
}

"verdict" (per view or top level) is a one-line summary under the role tag, for cards shared on
their own; "card_footer": {"tests": "...", "public": "..."} is printed at the foot of each exported
PNG so an image carries its source.

Verdicts can differ per view: "tests": {"strong", "watch", "use"} for what you use the tier for on
your own machine, "public": {...} for the general picture from published benchmarks; top-level
"strong"/"watch"/"use" fill in for a view that has none.

The card headline shows three figures: decode (speed.value), prefill (measured on the longest needle
prompt, or "prefill": {"value", "label"} as a fallback) and the Artificial Analysis Intelligence Index
("aa_index", or a public benchmark named "AA Intelligence Index ...") on the published view, and the
mean pass rate over the l3msbench tasks on the tests view. "figures": [...] inside a view overrides all three.

Icons: grid (MoE), nib, bolt, loop, stack, letter (default). Models missing from the notes still get
a card with their measured stats. Every claim in "strong" and "watch" should be checked against
summary.json before publishing: the page shows both side by side.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PALETTE = ["light-dark(#d6127e,#ff5fae)", "light-dark(#a8551b,#d98a4e)", "light-dark(#1d6f8c,#5fb4d3)",
           "light-dark(#2f7d3a,#6cc47a)", "light-dark(#6b4fb8,#a993ec)", "light-dark(#7a6a12,#d1bd4a)"]
HA_CASES = ("ha_bedtime", "ha_garage_open", "ha_garage_closed", "ha_ups", "hermes_llama_swap")


def _sizes(s):
    return sorted((k for k in s if k.startswith("needle_")), key=lambda k: int(k.split("_")[1]))


def measured(s, max_n):
    """Card stats and chart values for one model's summary block. Missing data stays None."""
    out, stats = {}, []

    def rounds(n, full):
        return f"{n} of {full} samples" if full and n < full else ""

    ha = [s[c] for c in HA_CASES if c in s]
    if ha:
        p, n = sum(x["pass"] for x in ha), sum(x["n"] for x in ha)
        out["agent"] = (p / n, f"{p}/{n}")
        stats.append(["Agent cases", f"{p}/{n}", rounds(n, max_n.get("agent"))])
    else:
        stats.append(["Agent cases", "pending", ""])
    pr = s.get("prose")
    if pr:
        out["prose"] = (pr["gates_pass"] / pr["n"], f"{pr['gates_pass']}/{pr['n']}")
        stats.append(["Prose checks", f"{pr['gates_pass']}/{pr['n']}", ""])
    else:
        stats.append(["Prose checks", "pending", ""])
    sizes = _sizes(s)
    big = s[sizes[-1]] if sizes else None
    if big and big.get("pp_med"):
        out["pp"] = (big["pp_med"], f"{big['pp_med']:,.0f}")
    if sizes:
        f, n = sum(s[k]["found"] for k in sizes), sum(s[k]["n"] for k in sizes)
        out["needle"] = (f / n, f"{f}/{n}")
        stats.append(["Needle recall", f"{f}/{n}", ""])
        if big.get("elapsed_med"):
            out["needle_t"] = (big["elapsed_med"], f"~{big['elapsed_med']:.0f} s")
    else:
        stats.append(["Needle recall", "pending", ""])
    for gt, label in (("game_spec", "Spec game"), ("game_open", "Open Mario")):
        g = s.get(gt)
        if not g:
            stats.append([f"{label} plays", "pending", ""])
            continue
        graded = g.get("graded", 0) == g["n"]
        k, verb = (g["playable"], "plays") if graded else (g["syntax_ok"], "parses")
        out[gt] = (k / g["n"], f"{k}/{g['n']}", verb)
        stats.append([f"{label} {verb}", f"{k}/{g['n']}", ""])
        if gt == "game_open":
            if g.get("lines_med"):
                out["open_lines"] = (g["lines_med"], f"{g['lines_med']:,.0f}")
            if g.get("mario_features_med") is not None:
                out["mario"] = (g["mario_features_med"], f"{g['mario_features_med']:g}")
    if s.get("load_s"):
        out["load"] = (s["load_s"], f"{s['load_s']:.0f} s")
    return stats, out


def _fmt(v, unit=""):
    return (f"{v:,.0f}" if abs(v) >= 1000 else f"{v:g}") + unit


def public_view(pub, ids):
    """Published benchmarks: rank by spread between the best and worst model, surface the top N.

    pub = {"top": 5, "source": "...", "notes": [...], "benchmarks": [
             {"name": "Terminal Bench 4.1", "unit": "%", "scores": {"qwen4-35b-a3b": 21.2, ...}},
             {"name": "AA-Omniscience non-hallucination rate", "short": "AA non-hallucination", ...},
             {"name": "AA hallucination rate", "lower_better": true, ...}]}
    "short" is the label on the cards, where width is tight; the chart and full table use "name".
    Spread is (best - worst) / best, so a benchmark where one model is near zero ranks first."""
    if not pub:
        return None
    rows, stats, table = [], {i: [] for i in ids}, []
    for b in pub["benchmarks"]:
        sc = {i: b["scores"][i] for i in ids if b["scores"].get(i) is not None}
        if len(sc) < 2:
            continue
        lo_better = b.get("lower_better", False)
        best = (min if lo_better else max)(sc, key=sc.get)
        hi, lo = max(sc.values()), min(sc.values())
        spread = (hi - lo) / hi if hi else 0
        table.append({"name": b["name"], "short": b.get("short", b["name"]), "spread": spread, "best": best, "lower_better": lo_better,
                      "unit": b.get("unit", ""), "scores": {i: _fmt(v, b.get("unit", "")) for i, v in sc.items()}, "_raw": sc})
    table.sort(key=lambda t: -t["spread"])
    for t in table[:pub.get("top", 5)]:
        rows.append({"label": t["name"], "unit": f"{t['spread'] * 100:.0f}% spread" + (", lower is better" if t["lower_better"] else ""),
                     "max": max(t["_raw"].values()) * 1.08, "values": {i: [v, t["scores"][i]] for i, v in t["_raw"].items()}})
        for i in ids:
            if i in t["_raw"]:
                stats[i].append([t["short"], t["scores"][i], "", t["best"] == i])      # the star marks the best
    for t in table:
        t.pop("_raw")
    return {"rows": rows, "stats": stats, "table": table, "notes": pub.get("notes", []),
            "rows_note": pub.get("rows_note", f"Ranked by the gap between the best and worst score. "
                                              f"Published numbers at full precision, not measured on this machine.")}


def _font_faces():
    """Iosevka Aile (SIL OFL, from carteakey.dev) inlined, so the page and its PNGs need no font host."""
    import base64
    out = []
    for w in (400, 600, 800):
        f = os.path.join(HERE, "templates", "fonts", f"iosevka-aile-{w}-normal.woff2")
        if os.path.exists(f):
            b = base64.b64encode(open(f, "rb").read()).decode()
            out.append(f"@font-face{{font-family:'Iosevka Aile';src:url(data:font/woff2;base64,{b}) format('woff2');"
                       f"font-weight:{w};font-style:normal;font-display:swap}}")
    return "\n".join(out)


def build(out_dir, notes_path=None):
    summ = json.load(open(os.path.join(out_dir, "summary.json")))
    notes_path = notes_path or os.path.join(out_dir, "cards.json")
    notes = json.load(open(notes_path)) if os.path.exists(notes_path) else {}
    nm = notes.get("models", {})
    skip = set(notes.get("exclude", []))
    order = [m for m in nm if m in summ and m not in skip] + [m for m in summ if m not in nm and m not in skip]
    max_n = {"agent": max((sum(summ[m][c]["n"] for c in HA_CASES if c in summ[m]) for m in order), default=0)}
    models, vals = [], {}
    for i, mid in enumerate(order):
        info = nm.get(mid, {})
        stats, v = measured(summ[mid], max_n)
        for st in stats:                                     # hand notes ride beside a measured stat
            extra = (info.get("stat_notes") or {}).get(st[0])
            if extra:
                st[2] = f"{st[2]}, {extra}" if st[2] else extra
        vals[mid] = v
        sp, pp = info.get("speed") or {}, v.get("pp")
        aa = info.get("aa_index")
        if aa is None:
            for bm in (notes.get("public") or {}).get("benchmarks", []):
                if bm["name"].startswith("AA Intelligence Index") and bm["scores"].get(mid) is not None:
                    aa = bm["scores"][mid]
        rates = [v[k][0] for k in ("agent", "prose", "needle", "game_spec", "game_open") if k in v]
        base = [{"value": sp.get("value"), "label": sp.get("label", "t/s decode")},
                {"value": pp[1] if pp else (info.get("prefill") or {}).get("value"),
                 "label": "t/s prefill, 128k" if pp else (info.get("prefill") or {}).get("label", "t/s prefill")}]
        views = {}
        full = len(rates) == 5                           # a mean over fewer tasks flatters: show it as partial
        for view, third in (("tests", {"value": (f"{100 * sum(rates) / len(rates):.0f}%" if full else "partial") if rates else None,
                                       "label": "qualms pass rate" if full else f"qualms pass rate, {len(rates)} of 5 tasks done"}),
                            ("public", {"value": None if aa is None else f"{aa:g}", "label": "AA Intelligence Index"})):
            vi = info.get(view) or {}                    # per-view verdicts; top-level ones are the fallback
            views[view] = {"figures": vi.get("figures") or base + [third],
                           **{k: vi.get(k, info.get(k, [] if k not in ("use", "verdict") else "")) for k in ("strong", "watch", "use", "verdict")}}
        models.append({"views": views, "id": mid, "name": info.get("name", mid), "short": info.get("short", info.get("name", mid)),
                       "icon": info.get("icon", "letter"), "color": info.get("color", PALETTE[i % len(PALETTE)]),
                       "stack": info.get("stack", ""), "role": info.get("role", ""), "speed": info.get("speed"),
                       "stats": stats})
    rows = []
    if any((m.get("speed") or {}).get("num") for m in models):
        top = max((m["speed"] or {}).get("num", 0) for m in models)
        rows.append({"label": "Steady decode", "unit": "t/s, from the speed bench", "max": top * 1.08,
                     "values": {m["id"]: [m["speed"]["num"], m["speed"]["value"]] for m in models if (m.get("speed") or {}).get("num")}})

    def row(key, label, unit, maxv=None):
        have = {m: vals[m][key] for m in vals if key in vals[m]}
        if not have:
            return
        top = maxv or max(x[0] for x in have.values()) * 1.08
        rows.append({"label": label, "unit": unit, "max": top, "values": {m: [x[0], x[1]] for m, x in have.items()}})
    row("pp", "Prefill at the longest needle", "t/s")
    row("needle_t", "Longest needle read time", "seconds, shorter is better")
    row("open_lines", "Open Mario build size", "lines, median")
    row("mario", "Mario features attempted", "of 17, attempted (median)", 17)
    row("load", "Load to first reply", "seconds, shorter is better")
    rows += notes.get("extra_rows", [])
    data_public = public_view(notes.get("public"), [m["id"] for m in models])
    data = {"public": data_public, "headline": notes.get("headline", f"{len(models)} local models, side by side"),
            "lede": notes.get("lede", ""), "status": notes.get("status", ""), "source": notes.get("source", f"Source: {out_dir}"),
            "rows_note": notes.get("rows_note"), "card_footer": notes.get("card_footer", {}), "models": models, "rows": rows, "notes": notes.get("notes", [])}
    tpl = open(os.path.join(HERE, "templates", "model-cards.html")).read()
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    tpl = tpl.replace("/*__FONTS__*/", _font_faces())
    return (tpl.replace("__TITLE__", notes.get("title", "Model cards"))
               .replace("/*__DATA__*/null", blob))


def export_png(html_path, out_dir, theme="light", width=420, scale=2):
    """Save each card, in both views, as its own PNG (needs Playwright + Chromium)."""
    from playwright.sync_api import sync_playwright
    os.makedirs(out_dir, exist_ok=True)
    saved = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        # one column of cards at the given width: the phone layout stacks them
        page = br.new_page(viewport={"width": width + 32, "height": 1000}, device_scale_factor=scale)
        for view in ("tests", "public"):
            page.goto("file://" + os.path.abspath(html_path) + "#" + view, wait_until="networkidle")
            page.evaluate(f"document.documentElement.dataset.theme='{theme}';document.documentElement.classList.add('export')")
            if view == "public" and not page.query_selector("#tab-public"):
                continue
            for k, el in enumerate(page.query_selector_all("article.card")):
                name = el.query_selector("h2").inner_text().strip().lower().replace(" ", "-").replace(".", "")
                path = os.path.join(out_dir, f"{k + 1}-{name}-{view}-{theme}.png")
                el.screenshot(path=path)
                saved.append(path)
            # all cards side by side, sections lined up by the subgrid
            row = br.new_page(viewport={"width": 1320, "height": 1000}, device_scale_factor=scale)
            row.goto("file://" + os.path.abspath(html_path) + "#" + view, wait_until="networkidle")
            row.evaluate(f"document.documentElement.dataset.theme='{theme}';document.documentElement.classList.add('export')")
            path = os.path.join(out_dir, f"0-all-{view}-{theme}.png")
            row.query_selector("#cards").screenshot(path=path)
            saved.append(path)
            row.close()
        br.close()
    return saved


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--notes")
    ap.add_argument("--html")
    ap.add_argument("--png", action="store_true", help="also save each card as a PNG in OUT/cards/ (needs Playwright)")
    ap.add_argument("--theme", default="light", choices=["light", "dark"])
    a = ap.parse_args()
    path = a.html or os.path.join(a.out, "model-cards.html")
    open(path, "w").write(build(a.out, a.notes))
    print(f"model cards: {path}")
    if a.png:
        for p in export_png(path, os.path.join(os.path.dirname(path), "cards"), a.theme):
            print(f"   {p}")


if __name__ == "__main__":
    sys.exit(main())
