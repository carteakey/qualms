# qualms redesign

Status: agreed 2026-12-22. Steps 1 to 3 are done, step 4 has started. qualms is qualitative first; checks and standard benchmarks support it.

Goal: one framework for benchmarking models, instead of six packages that grew separately.

## What is there now

| Piece | Own runner | Own result format | Own page |
|---|---|---|---|
| `qualms/` CLI + CAKEbench | yes | `metadata.json`, `perf.json`, `scores.json` | PNG charts |
| l3msbench | yes | `raw/<model>/<task>/*.json`, `summary.json` | `review.html`, `model-cards.html` |
| CRTBench | no, by submission | `data.json` | arcade with blind duels |
| VoxelBench | no, by hand | `NOTES.md` | static folder |
| quantbench | yes, on Colab | `rows.jsonl`, `gen/<tier>/*.json` | none |
| BlenderBench | no | none | none |

Super Mario is prompted in three places and the cyberpunk train in two. `runs/`, `model_configs/` and `run_eval.py` are from
earlier versions.

## Target

```text
tasks/<suite>/<task>.txt  prompt (.yaml when it has a test); catalog.yaml for titles and credits; sets/ for groups
qualms/
  run/                    endpoint runner (any OpenAI-compatible server) and the Colab quant-tier job
  grade/                  web page, Blender, code tests, agent, prose, needle
  results.py              the one result format
runs/<run-id>/            published runs
site/                     one site built from runs/
archive/                  old runs and configs, kept as they are
```

**Suites** replace the separate benchmark brands: `build` (castle, train, Mario, raycaster, Tetris, city, lighthouse),
`code` (CAKEbench algorithms and debugging), `reasoning`, `agent` (Home Assistant, shell), `writing`, `recall`, and
`fidelity` (KLD against the original weights).

**One result record** per sample: model, quant, file revision, engine and commit, machine, sampling, seed, prompt hash,
output, reasoning, tokens, speed, finish reason, grade. A run without its engine, machine and prompt hash is not publishable.

The CRTBench name stays for the arcade part of the gallery. Each task names whoever its idea came from.

**One site:** Compare (blind pair, then reveal, with scores and intervals), Gallery (the current arcade plus scenes and
renders), Models (cards), Runs (raw tables). The published `/crtbench/` and `/l3msbench/` addresses keep working.

## Order

Each step is its own pull request and leaves the published site working.

1. [x] Result format, with converters for l3msbench and quantbench data. CRTBench is still to do, and moves to step 5. Checked by counting samples before and after.
2. [x] Compare page on that format, first used for the Muse pilot.
3. [x] Move prompts into `tasks/`, removing duplicates but keeping each published prompt's hash. Nine identical copies were
   dropped. The Home Assistant, shell and needle cases stay in l3msbench's code until step 4.
4. Merge the runners behind the `qualms` command; move the graders over with their tests. Started: the Colab side is one resumable
   campaign runner ([`campaign.py`](../benchmarks/quantbench/campaign.py)). It runs build, code, reasoning and writing tasks. Agent and recall tasks still need to run through it.
5. New site shell and gallery; old addresses redirect.
6. Move `runs/`, `model_configs/` and `run_eval.py` into `archive/`. Nothing is deleted.
