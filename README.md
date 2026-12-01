# qualms 🧪

**Qual**itative **L**L**M** Evaluation — a lightweight framework for testing open-source models side-by-side.

Built for vibe-coding benchmarks, visual quality checks, and performance comparisons of small OSS models served via [llama.cpp](https://github.com/ggml-org/llama.cpp).

## Features

- **Multi-model evaluation** — run the same prompt against multiple models sequentially or in parallel
- **Server orchestration** — auto-start/stop `llama-server` instances with retry backoff & per-model configs
- **Performance benchmarking** — captures prompt processing speed, generation speed (tk/s), token counts
- **Auto-scoring & Test Harnesses** — run code, assert expected outputs, calculate correctness scores
- **CAKEbench aggregation & Leaderboards** — weighted domain scoring and markdown + image leaderboard generation
- **Structured results** — every run saved with metadata, raw output, extracted code, and perf metrics  
- **Comparison plots** — dark-themed bar charts for gen speed, prompt speed, token counts
- **Blind evaluation** — anonymize model identities for unbiased human scoring (`--blind`)
- **Screenshot capture** — auto-run generated code and capture window screenshots (`--run-outputs`)

## Quick Start

```bash
# Install dependencies
pip install -e .

# Dry run (validate everything, generate dummy plots)
qualms \
    --models model_configs/gpt_oss_120b_high.yaml model_configs/qwen3_coder_next.yaml \
    --prompt prompts/bouncing_balls.txt \
    --dry-run

# Run an entire prompt set
qualms \
    --models model_configs/gpt_oss_120b_high.yaml model_configs/qwen3_coder_next.yaml \
    --prompt-set prompt_sets/algorithms.yaml \
    --dry-run

# Parallel evaluation (servers already running on distinct ports)
qualms \
    --models model_configs/gpt_oss_120b_high.yaml model_configs/qwen3_coder_next.yaml \
    --prompt prompts/bouncing_balls.txt \
    --no-start-server --parallel

# Blind evaluation with auto-screenshots
qualms \
    --models model_configs/gpt_oss_120b_high.yaml model_configs/qwen3_coder_next.yaml \
    --prompt prompts/bouncing_balls.txt \
    --blind --run-outputs --display-seconds 8
```

> **Note:** `python run_eval.py` is also fully supported and delegates directly to the `qualms` CLI.

## Results Structure

Each run creates a timestamped directory:

```
results/bouncing_balls_20260218_153306/
├── metadata.json           # Run metadata
├── comparison.png          # Performance comparison chart
├── summary_table.png       # Summary table image
├── blind_key.json          # Model identity mapping (only with --blind)
├── scores.json             # Automated scores (if eval_type == auto)
├── gpt_oss_120b_high/
│   ├── output.txt          # Raw model output
│   ├── output.py           # Extracted Python code
│   ├── perf.json           # Performance metrics
│   └── screenshot.png      # Window capture (only with --run-outputs)
└── qwen3_coder_next/
    ├── output.txt
    ├── output.py
    ├── perf.json
    └── screenshot.png
```

## Adding Models & Prompts

**New model** — create a YAML file in `model_configs/`:
```yaml
name: "My-Model"
alias: "org/model-name"
model_path: "/path/to/model.gguf"
port: 8001
server_args:
  fit: "on"
  threads: 10
  flash-attn: "on"
```

**New prompt** — drop a `.txt` or `.yaml` file in `prompts/`:
```
Write a Python program that simulates a double pendulum...
```

For auto-evaluated prompts, specify `eval_type: auto` and expected outputs in a YAML file:
```yaml
name: "Fibonacci Sequence"
user_prompt: "Write a function fib(n) that returns the nth Fibonacci number."
eval_type: "auto"
temperature: 0.0
expected_output:
  - "fib(10) = 55"
test_harness: |
  print(f"fib(10) = {fib(10)}")
```

## CLI Flags

| Flag | Description |
|------|-------------|
| `--models` / `-m` | Model config YAML paths (one or more) |
| `--prompt` / `-p` | Single prompt file path (.txt or .yaml) |
| `--prompt-set` | Prompt set YAML path (runs all prompts in set) |
| `--no-start-server` | Skip server orchestration (servers already running) |
| `--parallel` | Concurrently evaluate models (requires `--no-start-server`) |
| `--dry-run` | Validate configs, generate dummy results |
| `--blind` | Anonymize model names for unbiased evaluation |
| `--run-outputs` | Run generated code + capture screenshots |
| `--display-seconds` | Seconds before capturing screenshot (default: 5) |
| `--output-dir` / `-o` | Custom results directory |
| `--max-tokens` | Max generation tokens (default: 16384) |
| `--verbose` / `-v` | Enable DEBUG logging |
| `--quiet` / `-q` | Suppress INFO logs |

## Dependencies

- Python 3.10+
- `requests`, `pyyaml`, `matplotlib`
- Optional: `Pillow` (or `xdotool` + `imagemagick` / `scrot`) for `--run-outputs` screenshot capture
- [llama.cpp](https://github.com/ggml-org/llama.cpp) `llama-server` binary
