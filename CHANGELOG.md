# Changelog

All notable changes to quaLLM are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- **Task library** (`tasks/`): every prompt in one place by suite, with titles and credits in `catalog.yaml` and groups in `sets/`. Prompt text is unchanged. Old `benchmarks/*/prompts/` and `prompt_set(s)` paths are gone.
- **Compare page** (`/compare/`), a shared run format, `python -m qualms.publish` and `python -m qualms.site`.
- **quantbench** (`benchmarks/quantbench/`): plan, specs and Colab jobs that compare a model's original weights with its local quants on one pinned llama.cpp build.
- **BlenderBench** (`benchmarks/blenderbench/`): first prompt, a scripted lighthouse scene rendered headless.
- **l3msbench** package (`benchmarks/l3msbench/`), moved over from l3ms: `l3msbench.py` runs n-sample, resumable quality evals against any OpenAI-compatible router (fake Home Assistant and shell agent tasks graded on final state and safety, prose style gates, a spec platformer and an open-ended Super Mario Bros. clone played in headless Chromium with 17-feature SMB coverage, 32k/128k needles) and writes `summary.md`, `summary.json` and a blind `review.html`; `speed_probe.py` measures steady greedy and sampled decode, prefill, draft acceptance and a 4k needle on llama-style servers.
- **Model cards** (`benchmarks/l3msbench/cards.py`, `templates/model-cards.html`): a two-view comparison page, our tests and published benchmarks (top 5 by spread plus a full table), with decode, prefill and qualms pass rate or AA Intelligence Index on each card; `grade` builds it. Workflow in the `model-cards` agent skill.
- **2026-12-11 RTX 4070 4-way benchmark run** (`benchmarks/l3msbench/runs/2026-12-11-rtx4070/`, published to GitHub Pages under `/l3msbench/`): Playwright-graded head-to-head (`qwen4-iq3xxs-df2`, `qwen4-q4-mtp`, `inkling-2-mini`, `qwen38-flash-next-plat`), 54-sample interactive blind `review.html`, 2-view `model-cards.html`, playable games + screenshots, and `REPORT.md` covering T1-T4 (`l3ms_eval`, MarioBench, live `pi` coding on `l3ms#42`, and 64k-128k cross-file audit).

## [0.2.0] — 2026-02-18

### Added
- **CAKEbench** — personal LLM benchmark with scoring system, leaderboard spec, and multi-domain prompt evaluation (`CAKEBENCH.md`)
- GPT-OSS reasoning variants — `Low`, `Med`, `High` reasoning-level configs for both GPT-OSS-120B and GPT-OSS-20B
- Runtime error detection — `output.py` crashes now logged to `runtime_error.txt` with exit code and stderr
- Increased evaluation timeout to 30 minutes for long-running prompts

### Fixed
- Multi-fallback screenshot capture — tries xdotool → scrot → PIL in order, with proper error handling at each step

## [0.1.0] — 2026-02-18

### Added
- **Core evaluation framework** — `quallm` package with `config`, `orchestrator`, `runner`, `results`, and `plotting` modules
- **Prompt sets** — YAML-based prompt set definitions for batch evaluation across domains:
  - Algorithms (9 prompts), Vibe Coding (5), Debugging (1), ML From Scratch (1)
- **Curated prompts** — 16 hand-crafted prompts moved from inbox to `prompts/`
- **Model orchestration** — auto start/stop `llama-server` instances per model config with health checks
- **Performance capture** — prompt processing speed, generation speed (tk/s), token counts per model run
- **Structured results** — timestamped directories with metadata, raw output, extracted code, and perf metrics
- **Comparison plots** — dark-themed bar charts and summary tables via matplotlib
- **Blind evaluation** — `--blind` flag to anonymize model identities for unbiased human scoring
- **Screenshot capture** — `--run-outputs` flag to auto-run generated code and capture window screenshots
- **Dry-run mode** — `--dry-run` to validate configs and generate dummy results without running models
- **CLI** — full argument parser with `--models`, `--prompt`, `--prompt-set`, `--max-tokens`, `--output-dir`, etc.
- Initial model configs: `gpt_oss_120b.yaml`, `qwen3_coder_next.yaml`
- Shell helpers: `bench-llama-cpp.sh`, `bench-sweep-llama-cpp.sh`, `run-llama-cpp-gpt-oss.sh`, `run-llama-cpp-qwen3.sh`
