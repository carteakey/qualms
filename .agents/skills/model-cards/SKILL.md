---
name: model-cards
description: Compare local LLM tiers side by side as a model-card page, with an "Our tests" view built from an l3msbench run and a "Published benchmarks" view built from vendor and Artificial Analysis numbers. Use when asked to evaluate, compare or summarise models, to refresh the comparison after a new eval, or to add a model to it.
---

# Model cards

A two-view comparison page. **Our tests** shows what each tier does on this machine for the
jobs it is used for. **Published benchmarks** shows the general picture from the vendors' and
Artificial Analysis's numbers. Same cards, same models, separate verdicts.

First used for Qwen4-35B-A3B, Inkling 2 Mini and Qwen3.8-Flash-Next on 4 and 5 Dec 2026; the
notes file from that run is `benchmarks/l3msbench/examples/cards-2026-12-04.json`.

## 1. Run and grade the eval

```bash
python3 benchmarks/l3msbench/l3msbench.py run --url http://127.0.0.1:8080 \
  --models A,B,C --tasks ha,prose,game_spec,game_open,needle --n 3 --out results/l3msbench-YYYYmmdd
python3 benchmarks/l3msbench/l3msbench.py grade results/l3msbench-YYYYmmdd
```

`grade` plays the games in headless Chromium, writes `summary.json`, `summary.md`, `review.html`
and a first `model-cards.html` with measured stats only. A full run of three tiers takes about
10 hours; most of it is the open-ended game at `xhigh` effort.

## 2. Read the raw samples before writing anything

The summary counts; the samples explain. For every failure, open `raw/<model>/<task>/*.json`:

- an agent fail: is it the model, the mock, or the grader? (2026-12-04: one was a shell-mock bug,
  one was a model that asked permission correctly and the grader missed it.)
- a prose fail: which gate? `metrics` shows em dashes, banned phrases, contractions per 1k words,
  first person. Failing the voice rules is not bad writing; read two drafts side by side.
- a game: lines, tokens, `mario_features`, and whether it plays, not just parses.

Write these findings into the notes as "Read these numbers with care" entries.

## 3. Collect published numbers, and check them online

Start from the vendor's launch chart, then confirm each row against at least one other source
and the other models' own model cards. Add Artificial Analysis's Intelligence Index, AA-Omniscience
non-hallucination rate and anything else they rate all the models on. Record:

- the exact benchmark name and version (Terminal Bench 4.1 is not v2.1);
- that the numbers are full precision, not the local quant;
- where the harness changes the result (Inkling 2 Mini: 5.6% on Terminal Bench v4.0 with
  mini-swe-agent, 71.6% on v2.1 in its own harness).

`cards.py` ranks the benchmarks by spread, (best - worst) / best, and shows the top 5; the rest go
in a fold-out table. A model's wins can all be small and miss the top 5: say so in a note.

## 4. Write `cards.json` in the run directory

Format: the docstring of `benchmarks/l3msbench/cards.py`; worked example in `examples/`.

- `speed` is steady decode from the speed bench (`speed_probe.py`, greedy). Prefill comes from
  the eval's longest needle prompt, so all models are measured the same way.
- `tests` verdicts: specific, from this machine, tied to what the tier is used for (Home Assistant,
  the shell agent, chat, coding, blog drafts). Cite the test result.
- `public` verdicts: general capabilities from the published numbers. Test prompts like Mario are
  a way to measure, not a strength: write "clean, finished code", not "good at Mario".
- Every claim must match a number on the page. Don't carry a figure over from an earlier run on a
  different prompt (2026-12-05: the old MarioBench counts said Inkling attempted 4 of 17 features;
  this eval's prompt gave 14).
- A strength needs evidence. "Asked before killing a process" is not a strength if every model did
  it; a published score is not a strength of ours unless it's labelled published.
- `exclude` tiers that failed for configuration reasons and say why in a note.

## 5. Build, look, publish

```bash
python3 benchmarks/l3msbench/cards.py results/l3msbench-YYYYmmdd
```

Open `model-cards.html` at laptop width and at 390 px, in both views (`#public`), and check the
page has no sideways scroll on a phone. Then publish or share it. Headline figures per card:
decode, prefill, and the qualms pass rate (tests view) or the AA Intelligence Index (published view).
The qualms pass rate is the plain mean of the five task pass rates, so read it with the per-task rows.
