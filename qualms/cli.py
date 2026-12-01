#!/usr/bin/env python3
"""qualms — run an evaluation across one or more models.

Usage examples:

  # Run a single prompt:
  python run_eval.py \\
      --models model_configs/gpt_oss_120b.yaml model_configs/qwen3_coder_next.yaml \\
      --prompt prompts/bouncing_balls.txt

  # Run an entire prompt set:
  python run_eval.py \\
      --models model_configs/gpt_oss_120b.yaml model_configs/qwen3_coder_next.yaml \\
      --prompt-set prompt_sets/algorithms.yaml

  # Blind evaluation with screenshot capture:
  python run_eval.py \\
      --models model_configs/gpt_oss_120b.yaml model_configs/qwen3_coder_next.yaml \\
      --prompt-set prompt_sets/vibe_coding.yaml \\
      --blind --run-outputs
"""

import argparse
import json
import logging
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import yaml

from qualms.config import load_model_config, load_prompt, ModelConfig
from qualms.orchestrator import start_server, stop_server, is_server_ready
from qualms.runner import run_prompt, RunResult
from qualms.results import save_run, RESULTS_DIR
from qualms.plotting import plot_comparison, plot_summary_table
from qualms.scorer import score_output
from qualms.screenshots import run_outputs

log = logging.getLogger("qualms")


# ── Blind evaluation helpers ────────────────────────────────────
BLIND_NAMES = [
    "Model Alpha", "Model Beta", "Model Gamma", "Model Delta",
    "Model Epsilon", "Model Zeta", "Model Eta", "Model Theta",
]


def _blindify(results: list[RunResult]) -> tuple[list[RunResult], dict]:
    """Shuffle results and replace model names with anonymous labels.

    Returns (anonymized_results, blind_key) where blind_key maps
    anonymous names back to real model names.
    """
    indices = list(range(len(results)))
    random.shuffle(indices)

    blind_key = {}
    anon_results = []

    for new_idx, orig_idx in enumerate(indices):
        r = results[orig_idx]
        anon_name = BLIND_NAMES[new_idx] if new_idx < len(BLIND_NAMES) else f"Model {new_idx + 1}"
        blind_key[anon_name] = r.model_name

        anon_results.append(RunResult(
            model_name=anon_name,
            prompt_name=r.prompt_name,
            raw_output=r.raw_output,
            code_output=r.code_output,
            prompt_tokens=r.prompt_tokens,
            completion_tokens=r.completion_tokens,
            prompt_tk_s=r.prompt_tk_s,
            gen_tk_s=r.gen_tk_s,
            total_time_s=r.total_time_s,
            timestamp=r.timestamp,
        ))

    return anon_results, blind_key


# ── Summary printing ────────────────────────────────────────────
def _print_summary(results: list[RunResult], scores: dict | None = None) -> None:
    """Print a quick ascii summary table."""
    show_score = bool(scores)
    hdr = (
        f"{'Model':<25} {'Gen tk/s':>10} {'Prompt tk/s':>12} {'Tokens':>8} {'Time (s)':>10}"
        + (f" {'Score':>7}" if show_score else "")
    )
    print("\n" + "=" * len(hdr))
    print(hdr)
    print("-" * len(hdr))
    for r in results:
        score_col = ""
        if show_score and r.model_name in scores:
            sc = scores[r.model_name]["score"]
            score_col = f" {sc:>6d}%"
        print(f"{r.model_name:<25} {r.gen_tk_s:>10.1f} {r.prompt_tk_s:>12.1f} "
              f"{r.completion_tokens:>8} {r.total_time_s:>10.1f}{score_col}")
    print("=" * len(hdr) + "\n")


def _dummy_results(models: list[ModelConfig], prompt_name: str) -> list[RunResult]:
    """Generate fake results for --dry-run mode."""
    return [
        RunResult(
            model_name=m.name,
            prompt_name=prompt_name,
            raw_output="# Dry-run: no actual output generated.",
            code_output="# Dry-run placeholder",
            prompt_tokens=random.randint(200, 500),
            completion_tokens=random.randint(800, 3000),
            prompt_tk_s=round(random.uniform(50, 200), 1),
            gen_tk_s=round(random.uniform(5, 25), 1),
            total_time_s=round(random.uniform(30, 300), 1),
        )
        for m in models
    ]


def _load_prompt_set(path: str) -> tuple[list[str], dict]:
    """Load a prompt set YAML and return (list of prompt paths, prompt set metadata)."""
    with open(path) as f:
        data = yaml.safe_load(f)
    return data.get("prompts", []), data


def _run_model_sequential(
    model: ModelConfig,
    prompt,
    args,
) -> RunResult:
    """Start server (if needed), run a single model, stop server. For sequential mode."""
    proc = None
    try:
        if not args.no_start_server:
            log.info("Starting server for %s …", model.name)
            proc = start_server(
                model,
                log_file=str(args.output_dir / f"{model.safe_name}_server.log"),
            )
        else:
            if not is_server_ready(model.port):
                log.error("Server for %s not reachable on port %d", model.name, model.port)
                sys.exit(1)

        return run_prompt(model, prompt, max_tokens=args.max_tokens)
    finally:
        if proc is not None:
            stop_server(proc)


def _run_model_parallel(model: ModelConfig, prompt, max_tokens: int) -> RunResult:
    """Run a single model assuming its server is already up. For parallel mode."""
    return run_prompt(model, prompt, max_tokens=max_tokens)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="qualms — evaluate prompts across multiple models",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--models", "-m",
        nargs="+",
        required=True,
        help="Paths to model config YAML files",
    )
    prompt_group = parser.add_mutually_exclusive_group(required=True)
    prompt_group.add_argument(
        "--prompt", "-p",
        help="Path to a single prompt file (.txt or .yaml)",
    )
    prompt_group.add_argument(
        "--prompt-set",
        help="Path to a prompt set YAML (runs all prompts in the set)",
    )
    parser.add_argument(
        "--no-start-server",
        action="store_true",
        help="Skip server start/stop (assume servers already running)",
    )
    parser.add_argument(
        "--parallel",
        action="store_true",
        help="Run models concurrently (requires --no-start-server; each model needs its own port)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate configs and generate dummy results without running models",
    )
    parser.add_argument(
        "--blind",
        action="store_true",
        help="Anonymize model names for unbiased human evaluation",
    )
    parser.add_argument(
        "--run-outputs",
        action="store_true",
        help="Run generated output.py files and capture screenshots",
    )
    parser.add_argument(
        "--display-seconds",
        type=float,
        default=5.0,
        help="Seconds to display output window before capturing screenshot (default: 5)",
    )
    parser.add_argument(
        "--output-dir", "-o",
        type=Path,
        default=RESULTS_DIR,
        help=f"Base output directory (default: {RESULTS_DIR})",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=16384,
        help="Max tokens for generation (default: 16384)",
    )

    # Logging verbosity
    log_group = parser.add_mutually_exclusive_group()
    log_group.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable DEBUG-level logging",
    )
    log_group.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress INFO logs (WARNING and above only)",
    )

    args = parser.parse_args()

    # Configure log level
    if args.verbose:
        log_level = logging.DEBUG
    elif args.quiet:
        log_level = logging.WARNING
    else:
        log_level = logging.INFO

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    if args.parallel and not args.no_start_server:
        parser.error("--parallel requires --no-start-server (each model must already have its server running)")

    # ── Load configs ────────────────────────────────────────────
    models = [load_model_config(p) for p in args.models]

    # Resolve prompt list (single prompt or prompt set)
    if args.prompt_set:
        prompt_paths, prompt_set_meta = _load_prompt_set(args.prompt_set)
        set_eval_type = prompt_set_meta.get("eval_type")
        log.info("Prompt set: %s (%d prompts)", args.prompt_set, len(prompt_paths))
    else:
        prompt_paths = [args.prompt]
        set_eval_type = None

    prompts = [load_prompt(p) for p in prompt_paths]

    # Propagate prompt-set-level eval_type to individual prompts that were
    # loaded from plain .txt files (which default to "human").
    if set_eval_type:
        for p in prompts:
            if p.eval_type == "human":
                p.eval_type = set_eval_type

    for m in models:
        log.info("Model:  %s  (port %d)", m.name, m.port)

    # ── Run each prompt ─────────────────────────────────────────
    all_run_dirs = []

    for prompt in prompts:
        log.info("─" * 60)
        log.info("Prompt: %s (%s eval)", prompt.name, prompt.eval_type)

        if args.dry_run:
            log.info("*** DRY RUN — generating dummy results ***")
            results = _dummy_results(models, prompt.name)
        elif args.parallel:
            # ── Parallel: all servers already running ────────────
            log.info("Running %d models in parallel…", len(models))
            results_map: dict[str, RunResult] = {}
            with ThreadPoolExecutor(max_workers=len(models)) as executor:
                future_to_model = {
                    executor.submit(_run_model_parallel, model, prompt, args.max_tokens): model
                    for model in models
                }
                for future in as_completed(future_to_model):
                    model = future_to_model[future]
                    try:
                        results_map[model.name] = future.result()
                    except Exception as exc:
                        log.error("Model %s failed: %s", model.name, exc)
                        sys.exit(1)
            # Preserve original model order
            results = [results_map[m.name] for m in models]
        else:
            # ── Sequential: start/stop server per model ──────────
            results: list[RunResult] = []
            for model in models:
                result = _run_model_sequential(model, prompt, args)
                results.append(result)

        # ── Blind mode ──────────────────────────────────────────
        blind_key = None
        if args.blind:
            results, blind_key = _blindify(results)
            log.info("🔒 Blind mode: model identities anonymized")

        # ── Save results ────────────────────────────────────────
        run_dir = save_run(results, prompt.name, output_dir=args.output_dir)
        all_run_dirs.append(run_dir)

        if blind_key:
            blind_path = run_dir / "blind_key.json"
            blind_path.write_text(json.dumps(blind_key, indent=2))
            log.info("🔑 Blind key saved to %s (open AFTER scoring!)", blind_path)

        # ── Generate plots ──────────────────────────────────────
        plot_comparison(results, run_dir / "comparison.png")
        plot_summary_table(results, run_dir / "summary_table.png")

        # ── Auto-score (eval_type == "auto") ────────────────────
        scores: dict | None = None
        if prompt.eval_type == "auto":
            log.info("Auto-scoring %s …", prompt.name)
            scores = {}
            for r in results:
                code_path = run_dir / r.model_name.lower().replace(" ", "_").replace("/", "_").replace("-", "_") / "output.py"
                sc, verdict = score_output(
                    code_path,
                    prompt.expected_output,
                    prompt.test_harness,
                )
                scores[r.model_name] = {"score": sc, "verdict": verdict}
                log.info("  %-25s → %3d/100  %s", r.model_name, sc, verdict)

            (run_dir / "scores.json").write_text(json.dumps(scores, indent=2))

        # ── Run outputs + capture screenshots ───────────────────
        if args.run_outputs and prompt.extract_code and prompt.eval_type == "human":
            run_outputs(run_dir, display_seconds=args.display_seconds)

        # ── Print summary ───────────────────────────────────────
        _print_summary(results, scores)
        log.info("Results saved to: %s", run_dir)

        if prompt.extract_code and prompt.eval_type == "human" and not args.run_outputs:
            for r in results:
                safe = r.model_name.lower().replace(" ", "_").replace("/", "_").replace("-", "_")
                code_path = run_dir / safe / "output.py"
                if code_path.exists():
                    log.info("Run visual eval: python %s", code_path)

    # ── Final summary ───────────────────────────────────────────
    if len(all_run_dirs) > 1:
        log.info("═" * 60)
        log.info("Prompt set complete: %d prompts evaluated", len(all_run_dirs))
        for d in all_run_dirs:
            log.info("  📁 %s", d)

    if args.blind:
        print("🔒 Models are anonymized. Score them first, then check blind_key.json!")


if __name__ == "__main__":
    main()
