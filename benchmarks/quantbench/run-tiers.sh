#!/usr/bin/env bash
# Run a quantbench spec (full precision + quant tiers) on a Colab GPU.
#   benchmarks/quantbench/run-tiers.sh <pro|pro2> <G4|A100|L4> <spec-name> <llama-bin.tgz> [out_dir]
# The VM runner and Google logins live in l3ms (maintenance/colab), shared with its fine-tuning lane: set L3MS_ROOT
# if it is not at ~/repos/l3ms. COLAB_MAX_CU and COLAB_JOB_TIMEOUT pass through to it.
set -euo pipefail
[[ $# -ge 4 ]] || { sed -n '2,6p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2; }
here="$(cd -- "$(dirname -- "$0")" && pwd)"; bench="$(dirname "$here")"; root="$(dirname "$bench")"
runner="${L3MS_ROOT:-$HOME/repos/l3ms}/maintenance/colab/run-job.sh"
[[ -x "$runner" ]] || { echo "ERROR: Colab runner not found: $runner" >&2; exit 2; }
b="$(mktemp -d)"; trap 'rm -rf "$b" "$b.tgz"' EXIT
cp "$here/specs/$3.json" "$b/spec.json"; cp "$here/jobs/quant_tiers.py" "$here/corpus.txt" "$b/"; cp "$4" "$b/llama-bin.tgz"
# prompt paths in a spec are relative to benchmarks/
python3 -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1]))["prompts"].values()))' "$b/spec.json" |
  while IFS= read -r p; do install -D -m 644 "$bench/$p" "$b/$p"; done
tar -C "$b" -czf "$b.tgz" .
"$runner" "$1" "$2" "$b.tgz" "python3 quant_tiers.py spec.json" "${5:-$root/results/quantbench-$3-$(date +%Y%m%d-%H%M%S)}"
