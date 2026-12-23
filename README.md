# qualms 🧪

**Qual**itative **L**L**M** Evaluation — a lightweight, endpoint-first evaluation framework and collection of home-grown benchmark packages.

Works against any OpenAI-compatible API: a local [`l3ms`](https://github.com/carteakey/l3ms) / `llama-swap` router (`:8080`), `llama-server`, vLLM, Colab, or hosted APIs.

## What qualms is for

Leaderboards already cover how many tasks a model passes. qualms looks at what they tend to miss: whether the game is fun,
the page looks designed, the prose sounds like a person, and the scene has ideas in it. Judgement comes first, with checks
and standard benchmarks as support.

Opinions are only useful if they are fair, so:

- names stay hidden until after the vote, and each vote can say what decided it
- every sample is shown, including the failures, with no best-of picks
- prompt, settings, quant, engine and machine are published with each result
- one person's taste is reported as that, with the number of votes beside it

Ideas borrowed from others are listed in [CREDITS.md](CREDITS.md). The plan for merging the packages below into one framework
is in [docs/REDESIGN.md](docs/REDESIGN.md).

The full list of tests, their weak spots and what we want to add is in [docs/SUITE.md](docs/SUITE.md).

## Tasks

All prompts live in [`tasks/`](tasks/), grouped by what they test: `build`, `code`, `reasoning` and `writing`. Titles and
credits are in [`tasks/catalog.yaml`](tasks/catalog.yaml), and ready-made groups to run are in [`tasks/sets/`](tasks/sets/).

To add one, put `tasks/<suite>/<id>.txt` in place and give it a title and a credit in the catalog. Once a result uses a
prompt, don't edit it, because its hash is part of the result. Add a new task instead.

## Benchmark Packages

Each benchmark lives as a self-contained package under [`benchmarks/`](benchmarks/):

| Package | Focus | Contents |
|---|---|---|
| [**CAKEbench**](benchmarks/cakebench/README.md) | Automated correctness, debugging, ML-from-scratch, reasoning traps, HTML/Tkinter vibe coding, and fast `l3ms` quality gates | [`tasks/`](tasks/), [`tasks/sets/`](tasks/sets/) |
| [**CRTBench**](benchmarks/crtbench/README.md) | One-shot playable retro arcade & 3D game synthesis (platformers, raycasters, mazes, falling blocks) with blind-duel web gallery | [`index.html`](benchmarks/crtbench/index.html), [`games/`](benchmarks/crtbench/games/), [`scripts/validate.py`](benchmarks/crtbench/scripts/validate.py), [Live Arcade](https://carteakey.github.io/qualms/crtbench/) |
| [**l3msbench**](benchmarks/l3msbench/README.md) | Repeatable quality checks for local router tiers (multi-turn Home Assistant / shell agent tasks, prose voice gates, spec and open-ended Super Mario Bros. games graded in a headless browser, 32k/128k needles) plus an engine-agnostic speed probe | [`l3msbench.py`](benchmarks/l3msbench/l3msbench.py), [`speed_probe.py`](benchmarks/l3msbench/speed_probe.py), [Live Blind Review &amp; Cards](https://carteakey.github.io/qualms/l3msbench/) |
| [**VoxelBench**](benchmarks/voxelbench/README.md) | One-shot fully rendered 3D world synthesis (Three.js voxel medieval castle) with a curated reference implementation, scoring rubric, and headless smoke-test harness | [`tasks/`](tasks/), [`reference/`](benchmarks/voxelbench/reference/), [`scripts/smoke_test.sh`](benchmarks/voxelbench/scripts/smoke_test.sh) |
| [**BlenderBench**](benchmarks/blenderbench/README.md) | One-shot Blender Python scripts that model, light and render a scene headless (no runs yet) | [`tasks/`](tasks/) |
| [**quantbench**](benchmarks/quantbench/README.md) | Original weights vs local quants on one llama.cpp build: token-level KLD plus the build prompts above (in progress) | [`campaigns/`](benchmarks/quantbench/campaigns/), [`jobs/`](benchmarks/quantbench/jobs/) |

List all installed packages and prompt sets:

```bash
qualms --list-benchmarks
```

## Quick Start

```bash
# Install with uv (or pip install -e .)
uv sync --extra dev

# Run the fast L3MS quality gate against a live llama-swap router
LLAMA_SWAP_URL=http://127.0.0.1:8080 \
LLAMA_SWAP_API_KEY=... \
qualms \
    --target qwen38-flash-next-plat inkling-2-mini \
    --prompt-set tasks/sets/l3ms_gate.yaml

# Run a CRTBench retro game prompt (extracts output.html + thinking.md)
qualms \
    --base-url http://127.0.0.1:8080 \
    --target qwen38-flash-next-plat \
    --prompt-set tasks/sets/arcade.yaml \
    --dry-run

# Blind evaluation across models in parallel
qualms \
    --base-url http://127.0.0.1:8080 \
    --target model-a model-b \
    --prompt tasks/build/bouncing_balls.txt \
    --parallel --blind
```

> Legacy `--models model_configs/*.yaml` configs and optional local `llama-server` orchestration remain supported.

## Features

- **Endpoint-first CLI** — point `--target` + `--base-url` (or `LLAMA_SWAP_URL` / `OPENAI_BASE_URL`) at any OpenAI-compatible server without maintaining duplicate server YAML files
- **Reasoning trace capture** — captures `reasoning_content` and inline `<think>` blocks to `thinking.md` alongside extracted `output.py` / `output.html`
- **Auto-scoring & CAKEbench aggregation** — runs generated code with test harnesses, computes weighted CAKE scores, and builds markdown + PNG leaderboards
- **CRTBench showcase & validator** — playable single-file HTML game archive, local blind-duel Elo arena, CLI submission helper (`benchmarks/crtbench/scripts/submit.py`), and CI validator (`benchmarks/crtbench/scripts/validate.py`)
- **Blind evaluation & charts** — anonymizes model identities (`--blind`) and generates comparison plots

## Results Structure

Each run creates a timestamped directory under `results/`:

```text
results/coin_change_dp_20261130_213000/
├── metadata.json           # Run metadata
├── comparison.png          # Performance comparison chart
├── summary_table.png       # Summary table image
├── blind_key.json          # Model identity mapping (only with --blind)
├── scores.json             # Automated scores (if eval_type == auto)
└── qwen38_flash_next_plat/
    ├── output.txt          # Raw model output
    ├── thinking.md         # Reasoning trace (if returned)
    ├── output.py           # Extracted Python or output.html
    └── perf.json           # Token counts, tk/s, and reasoning stats
```

## Testing & Validation

```bash
# qualms framework tests
uv run --extra dev pytest tests/

# CRTBench tooling tests & dataset validator
python3 -m unittest discover -s benchmarks/crtbench/tests -v
python3 benchmarks/crtbench/scripts/validate.py
```

## Notes & History

Engineering journals and historical MarioBench/Qwen3.8 testing notes live under [`docs/`](docs/) and [`runs/`](runs/).
