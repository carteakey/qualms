#!/usr/bin/env python3
"""qualms — run qualitative and functional LLM evaluations across benchmark packages.

Usage examples:

  # Run against a live llama-swap / OpenAI-compatible endpoint (e.g. L3MS on :8080):
  LLAMA_SWAP_URL=http://127.0.0.1:8080 qualms \\
      --target qwen38-flash-next-plat inkling-2-mini \\
      --prompt-set benchmarks/cakebench/prompt_sets/l3ms_gate.yaml

  # Run a CRTBench retro game prompt:
  qualms \\
      --base-url http://127.0.0.1:8080 \\
      --target qwen38-flash-next-plat \\
      --prompt benchmarks/crtbench/prompts/super_mario.txt

  # Run using model config YAML files:
  qualms \\
      --models model_configs/gpt_oss_120b_high.yaml \\
      --prompt-set benchmarks/cakebench/prompt_sets/algorithms.yaml \\
      --dry-run

  # List installed benchmark packages and prompt sets:
  qualms --list-benchmarks
"""

import argparse
import json
import logging
import os
import random
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import yaml

from qualms.config import (
    ModelConfig,
    load_model_config,
    load_prompt,
    resolve_prompt_path,
)
from qualms.orchestrator import is_server_ready, start_server, stop_server
from qualms.plotting import plot_comparison, plot_summary_table
from qualms.results import RESULTS_DIR, save_run
from qualms.runner import RunResult, run_prompt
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
            reasoning_output=r.reasoning_output,
            code_extension=r.code_extension,
            prompt_tokens=r.prompt_tokens,
            completion_tokens=r.completion_tokens,
            prompt_tk_s=r.prompt_tk_s,
            gen_tk_s=r.gen_tk_s,
            total_time_s=r.total_time_s,
            timestamp=r.timestamp,
        ))

    return anon_results, blind_key


# ── Benchmark discovery ─────────────────────────────────────────
def _discover_benchmarks(root: Path = Path("benchmarks")) -> dict[str, list[Path]]:
    """Discover benchmark packages and their prompt sets under *root*."""
    found: dict[str, list[Path]] = {}
    if not root.exists():
        return found
    for pkg in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        sets: list[Path] = []
        single = pkg / "prompt_set.yaml"
        if single.exists():
            sets.append(single)
        ps_dir = pkg / "prompt_sets"
        if ps_dir.is_dir():
            sets.extend(sorted(ps_dir.glob("*.yaml")))
        found[pkg.name] = sets
    return found


def _print_benchmarks() -> None:
    benchmarks = _discover_benchmarks()
    if not benchmarks:
        print("No benchmark packages found under benchmarks/.")
        return
    print("Installed benchmark packages:")
    for name, sets in benchmarks.items():
        print(f"  - {name}")
        for ps in sets:
            print(f"      {ps}")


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


def _dummy_results(models: list[ModelConfig], prompt_name: str, language: str = "python") -> list[RunResult]:
    """Generate fake results for --dry-run mode."""
    ext = "html" if language == "html" else "py"
    code = "<!DOCTYPE html><html><body>Dry run</body></html>" if ext == "html" else "# Dry-run placeholder"
    return [
        RunResult(
            model_name=m.name,
            prompt_name=prompt_name,
            raw_output="# Dry-run: no actual output generated.",
            code_output=code,
            code_extension=ext,
            prompt_tokens=random.randint(200, 500),
            completion_tokens=random.randint(800, 3000),
            prompt_tk_s=round(random.uniform(50, 200), 1),
            gen_tk_s=round(random.uniform(5, 25), 1),
            total_time_s=round(random.uniform(30, 300), 1),
        )
        for m in models
    ]


def _load_prompt_set(path: str | Path) -> tuple[list[Path], dict]:
    """Load a prompt set YAML and return (resolved prompt paths, prompt set metadata)."""
    ps_path = Path(path)
    with open(ps_path) as f:
        data = yaml.safe_load(f)
    raw_prompts = data.get("prompts", [])
    resolved = [resolve_prompt_path(p, ps_path) for p in raw_prompts]
    return resolved, data


def _run_model_sequential(
    model: ModelConfig,
    prompt,
    args,
) -> RunResult:
    """Run a single model sequentially (using external endpoint or optional llama-server)."""
    proc = None
    try:
        if model.is_external_endpoint or args.no_start_server:
            if not model.is_external_endpoint and not is_server_ready(model.port):
                log.error("Server for %s not reachable on port %d", model.name, model.port)
                sys.exit(1)
        else:
            log.info("Starting server for %s …", model.name)
            proc = start_server(
                model,
                log_file=str(args.output_dir / f"{model.safe_name}_server.log"),
            )

        return run_prompt(model, prompt, max_tokens=args.max_tokens)
    finally:
        if proc is not None:
            stop_server(proc)


def _run_model_parallel(model: ModelConfig, prompt, max_tokens: int) -> RunResult:
    """Run a single model assuming its endpoint is already up. For parallel mode."""
    return run_prompt(model, prompt, max_tokens=max_tokens)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="qualms — evaluate prompts across models and benchmark packages",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--list-benchmarks",
        action="store_true",
        help="List installed benchmark packages and prompt sets, then exit",
    )
    parser.add_argument(
        "--models", "-m",
        nargs="+",
        help="Paths to model config YAML files",
    )
    parser.add_argument(
        "--target", "-t",
        nargs="+",
        help="Model IDs served by --base-url (e.g. llama-swap model IDs or API model names)",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("LLAMA_SWAP_URL") or os.environ.get("OPENAI_BASE_URL") or "http://127.0.0.1:8080",
        help="OpenAI-compatible endpoint base URL for --target (default: $LLAMA_SWAP_URL or http://127.0.0.1:8080)",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("LLAMA_SWAP_API_KEY") or os.environ.get("OPENAI_API_KEY") or "",
        help="Bearer API key for --target (default: $LLAMA_SWAP_API_KEY or $OPENAI_API_KEY)",
    )
    prompt_group = parser.add_mutually_exclusive_group()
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
        help="Skip local llama-server start/stop (always implied for --target endpoints)",
    )
    parser.add_argument(
        "--parallel",
        action="store_true",
        help="Run models concurrently (requires external endpoints or --no-start-server)",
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

    if args.list_benchmarks:
        _print_benchmarks()
        return

    if not args.models and not args.target:
        parser.error("Provide at least one model via --target or --models")
    if not args.prompt and not args.prompt_set:
        parser.error("Provide either --prompt or --prompt-set")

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

    # ── Load configs ────────────────────────────────────────────
    models: list[ModelConfig] = []
    if args.models:
        models.extend(load_model_config(p) for p in args.models)
    if args.target:
        models.extend(
            ModelConfig.from_endpoint(
                model_id=model_id,
                base_url=args.base_url,
                api_key=args.api_key,
            )
            for model_id in args.target
        )

    if args.parallel and not args.no_start_server and any(not m.is_external_endpoint for m in models):
        parser.error("--parallel requires --no-start-server or external endpoints (--target)")

    # Resolve prompt list (single prompt or prompt set)
    if args.prompt_set:
        prompt_paths, prompt_set_meta = _load_prompt_set(args.prompt_set)
        set_eval_type = prompt_set_meta.get("eval_type")
        set_language = prompt_set_meta.get("language")
        log.info("Prompt set: %s (%d prompts)", args.prompt_set, len(prompt_paths))
    else:
        prompt_paths = [Path(args.prompt)]
        set_eval_type = None
        set_language = None

    prompts = [load_prompt(p) for p in prompt_paths]

    # Propagate prompt-set-level defaults to plain .txt prompts
    if set_eval_type:
        for p in prompts:
            if p.eval_type == "human":
                p.eval_type = set_eval_type
    if set_language:
        for p in prompts:
            if p.language == "python":
                p.language = set_language

    for m in models:
        log.info("Model:  %s  (%s)", m.name, m.base_url)

    # ── Run each prompt ─────────────────────────────────────────
    all_run_dirs = []

    for prompt in prompts:
        log.info("─" * 60)
        log.info("Prompt: %s (%s eval, %s)", prompt.name, prompt.eval_type, prompt.language)

        if args.dry_run:
            log.info("*** DRY RUN — generating dummy results ***")
            results = _dummy_results(models, prompt.name, language=prompt.language)
        elif args.parallel:
            # ── Parallel: all endpoints already running ──────────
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
            # ── Sequential ───────────────────────────────────────
            results = []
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
                safe = r.model_name.lower().replace(" ", "_").replace("/", "_").replace("-", "_")
                code_path = run_dir / safe / f"output.{r.code_extension}"
                sc, verdict = score_output(
                    code_path,
                    prompt.expected_output,
                    prompt.test_harness,
                )
                scores[r.model_name] = {"score": sc, "verdict": verdict}
                log.info("  %-25s → %3d/100  %s", r.model_name, sc, verdict)

            (run_dir / "scores.json").write_text(json.dumps(scores, indent=2))

        # ── Run outputs + capture screenshots ───────────────────
        if args.run_outputs and prompt.extract_code and prompt.eval_type == "human" and prompt.language == "python":
            run_outputs(run_dir, display_seconds=args.display_seconds)

        # ── Print summary ───────────────────────────────────────
        _print_summary(results, scores)
        log.info("Results saved to: %s", run_dir)

        if prompt.extract_code and prompt.eval_type == "human" and not args.run_outputs:
            for r in results:
                safe = r.model_name.lower().replace(" ", "_").replace("/", "_").replace("-", "_")
                code_path = run_dir / safe / f"output.{r.code_extension}"
                if code_path.exists():
                    hint = "Open in browser" if r.code_extension == "html" else "Run visual eval: python"
                    log.info("%s: %s", hint, code_path)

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
