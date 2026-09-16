# TODO

Roadmap and task list for qualms / CAKEbench.

## 🔥 High Priority

- [x] **Auto-scorer** — run `output.py`, assert expected values, compute per-prompt score (0–100)
- [x] **CAKE score aggregation** — weighted average across prompt sets (Algos 35%, Vibe 25%, Debug 20%, ML 20%)
- [x] **Leaderboard generator** — render markdown + image leaderboard from scored results
- [x] **Expected outputs** — algorithm + debugging prompts converted to YAML with `expected_output` + `test_harness`

## 🛠️ Medium Priority

- [ ] **LLM-as-judge for vibe coding** — send screenshots to a vision model for automated visual quality scoring
- [ ] **Reasoning token analysis** — extract and compare thinking tokens vs output quality across reasoning levels
- [ ] **Historical tracking** — compare scores across runs over time, detect regressions
- [ ] **HTML report generation** — generate a rich HTML report per run with embedded plots, code, and screenshots
- [ ] **Prompt set: Agentic** — design multi-step, tool-use prompts for agentic evaluation
- [x] **Parallel model evaluation** — run multiple models concurrently when using `--no-start-server`

## 📦 Code Quality

- [x] **Add `pyproject.toml`** — proper Python packaging with entry point (`qualms` CLI)
- [x] **Unit tests** — test config loading, result serialization, blind evaluation logic, scorer, CAKE scoring
- [x] **CI pipeline** — GitHub Actions for lint + tests on push
- [x] **Type hints** — add `py.typed` marker and ensure full mypy coverage
- [x] **Logging cleanup** — configurable log level via `--verbose` / `--quiet` flags

- [ ] **MarioBench & Single-File Game Engine Suite** — Formalize open-ended game generation benchmark (`super_mario.txt`, `gta_procedural_city.txt`, `wolfenstein_raycaster.txt`, `tetris_srs.txt`). Automated evaluation via headless browser (syntax checks, console error monitoring, canvas draw validation, frame-rate/FPS profiling).
- [ ] **Qwen3.8 Calibrated Budget Run** — Re-run `super_mario.txt` with `--reasoning-budget 3000` at `temp: 1.0` to capture the fast (5–10 min) code delivery profile vs the 60k unconstrained run.
- [ ] Support non-llama.cpp backends (vLLM, Ollama, OpenAI-compatible APIs)
- [ ] Web UI dashboard for browsing results and scoring vibe-coding outputs
- [ ] Prompt difficulty calibration — tag prompts as easy/medium/hard and weight accordingly
- [ ] Model cost tracking — estimate $/run based on token counts and hardware utilization
- [ ] Export results to CSV / JSON-lines for external analysis
