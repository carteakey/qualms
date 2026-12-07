# TODO

Roadmap and task list for qualms / CAKEbench.

All open backlog items are tracked in [GitHub Issues](https://github.com/carteakey/qualms/issues) (`#1`–`#12`).

## Completed

- [x] **Auto-scorer** — run `output.py`, assert expected values, compute per-prompt score (0–100)
- [x] **CAKE score aggregation** — weighted average across prompt sets (Algos 35%, Vibe 25%, Debug 20%, ML 20%)
- [x] **Leaderboard generator** — render markdown + image leaderboard from scored results
- [x] **Expected outputs** — algorithm + debugging prompts converted to YAML with `expected_output` + `test_harness`
- [x] **Parallel model evaluation** — run multiple models concurrently when using `--no-start-server`
- [x] **Add `pyproject.toml`** — proper Python packaging with entry point (`qualms` CLI)
- [x] **Unit tests** — test config loading, result serialization, blind evaluation logic, scorer, CAKE scoring
- [x] **CI pipeline** — GitHub Actions for lint + tests on push
- [x] **Type hints** — add `py.typed` marker and ensure full mypy coverage
- [x] **Logging cleanup** — configurable log level via `--verbose` / `--quiet` flags
