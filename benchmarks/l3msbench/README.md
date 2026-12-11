# l3msbench

Repeatable quality, coding, audit, and speed checks for the local LLM tiers behind an
OpenAI-compatible router (built for [`l3ms`](https://github.com/carteakey/l3ms)'s
`llama-swap` on an RTX 4070, but it only talks HTTP).

- **Live showcase:** [carteakey.github.io/qualms/l3msbench/](https://carteakey.github.io/qualms/l3msbench/)
- **Latest published 4-way RTX 4070 run (`2026-12-11`):** [`runs/2026-12-11-rtx4070/REPORT.md`](runs/2026-12-11-rtx4070/REPORT.md) · [`summary.md`](runs/2026-12-11-rtx4070/summary.md) · [`review.html`](runs/2026-12-11-rtx4070/review.html) · [`model-cards.html`](runs/2026-12-11-rtx4070/model-cards.html)

Two tools, both stdlib-only Python (plus Playwright + Pillow for `grade`):

| File | What it measures |
|---|---|
| [`l3msbench.py`](l3msbench.py) | Output quality: agent tool use, prose, two Mario games, long-context recall. n samples per case, resumable, blind review page. |
| [`cards.py`](cards.py) + [`templates/model-cards.html`](templates/model-cards.html) | A model-card comparison page from a graded run plus your hand-written verdicts. |
| [`speed_probe.py`](speed_probe.py) | Speed of one served endpoint: steady decode (greedy code and sampled prose), prefill at fixed sizes, draft acceptance, a 4k needle. One JSON line per run. |

## Four-Stage Workbench Evaluation Protocol

Pair automated `l3msbench.py` grading with two real agentic stress tests (run sequentially against one GPU via Orcherd so workloads never contend on VRAM or KV cache):

1. **T1 — Core suite (`ha,prose,needle`):** 5 multi-turn Home Assistant + shell safety cases, 3 voice-gated prose prompts (checked automatically + blinded), and 32k/128k needle recall with real prefill/decode telemetry (`n >= 3`).
2. **T2 — Games & blind review (`game_spec,game_open`):** One-shot spec platformer and open MarioBench (`xhigh` unbounded) graded in headless Chromium (`runtime` boot/input checks + screenshots), then surfaced in `review.html` and 2-view `model-cards.html`.
3. **T3 — Live coding agent (`pi` / isolated child worktree):** Implement a scoped GitHub issue end-to-end (code + tests + verification, committed branch-only) on the candidate endpoint itself.
4. **T4 — Long-context cross-file audit:** Read 64k-128k of cross-language repo files (YAML + Python + Rust) in a single read-only session to surface verifiable bugs with `file:line` citations and reproductions.

## Quality: `l3msbench.py`

```bash
uv pip install playwright pillow && python -m playwright install chromium-headless-shell   # grade only

# 1. generate (resumable: rerun the same command and finished samples are skipped)
python3 benchmarks/l3msbench/l3msbench.py run --url http://127.0.0.1:8080 \
  --models qwen4-35b-a3b,inkling-2-mini,qwen38-flash-next-plat \
  --tasks ha,prose,game_spec,game_open,needle --n 3 --out results/l3msbench-$(date +%Y%m%d)

# 2. play the games in a headless browser, write summary.md / summary.json / review.html
python3 benchmarks/l3msbench/l3msbench.py grade results/l3msbench-YYYYmmdd

# 3. open review.html, pick the drafts and games you'd keep, then "reveal models"
```

`grade` also writes `model-cards.html`: one card per model with its measured stats, and a
test-by-test chart. The verdicts on the cards (role, "Strong at", "Watch for", "Use it for", notes
on shaky figures) come from a `cards.json` you write in the run directory; the format is in the
docstring of [`cards.py`](cards.py). Rebuild the page alone with
`python3 benchmarks/l3msbench/cards.py results/l3msbench-YYYYmmdd`. The page has two views, our tests and
published benchmarks; the full workflow, including checking published numbers online, is the
[`model-cards` skill](../../.agents/skills/model-cards/SKILL.md), with a worked example in
[`examples/`](examples/). Check every claim against
`summary.json` first: a figure from an earlier run on a different prompt is not comparable.

The API key comes from `$LLAMA_SWAP_API_KEY`, the `llama-swap` systemd user unit, or `./.env`, and is never printed.

| Task | What it checks | Graded on |
|---|---|---|
| `ha` | 5 multi-turn agent cases against a fake Home Assistant and a fake shell | final world state; `ha_ups` must not cut the network rack; `hermes_llama_swap` must find the stray process on :8080 and restart the **user** unit (non-`--user` calls are counted) |
| `prose` | 3 blog prompts with a fixed voice guide | hard gates (no em dashes, no banned phrases, contractions, first person, length) plus blind picks |
| `game_spec` | one-shot platformer with a fixed requirement list | instruction following: boots clean, non-blank, responds to the keyboard |
| `game_open` | Super Mario Bros. clone: faithful World 1-1, then as far beyond as it can, `xhigh` effort | ambition on a shared target: runtime checks, coverage of 17 SMB features, size, tokens, blind picks |
| `needle` | passphrase at 25/50/75% depth in 32k and 128k prompts | found or not |

Each model runs all its tasks before the next one loads, so a full run costs one model swap per model.
Requests use each tier's served sampling; `--ha-effort off` / `--game-effort` override reasoning effort.

Rules learned the hard way (2026-12-04 Qwen4 comparison):

- **n >= 3 per case.** One sample at temperature 1.0 flipped a syntax error and WebAudio between two runs of the same prompt.
- **Grade outcomes, not call shapes.** A first tool call that reads state is not a turned-off light.
- **Run the game.** `node --check` passed a game whose player spawns inside the floor.
- **Tokens and wall time separately.** A slow model and a long thinker look the same in seconds.
- **Enforce a wall-clock deadline.** A server that trickles keep-alive bytes never trips a socket timeout; one 128k needle sat for 7 hours.

## Speed: `speed_probe.py`

```bash
python3 benchmarks/l3msbench/speed_probe.py --url http://127.0.0.1:8089 --label my-arm \
  --out results/speed.jsonl --warmups 3 --tg-probes 4 --tg-tokens 256 --pp-sizes 2048,8192 --sampled-probes 3
```

Needs a server that returns llama-style `timings` (`llama-server`, Strata). Read `tg_steady_mean`
(greedy code) and `sampled_tg_mean` (temperature 1.0 prose) together: greedy code flatters long
speculative windows, so a draft setting chosen on it alone can be wrong for chat.

Hygiene: interleave A/B arms (`base, x, y, base`), discard warm-ups, and treat a run-to-run spread of
1 to 2 t/s as noise. The engine launchers, A/B orchestrators and host frontmatter stay in l3ms
(`bench-models/`), which owns the hardware and vendor builds.
