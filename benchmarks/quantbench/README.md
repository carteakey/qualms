# quantbench: full precision vs quants

Status: **the campaign runner works on Colab; the Muse pilot is its first full campaign** (2026-12-22).
Prompts are in [`tasks/`](../../tasks/), results go to the [Compare page](../../site/compare/).
The Colab logins and VM runner live in [l3ms](https://github.com/carteakey/l3ms) (`maintenance/colab/`), which also uses them for fine-tuning.

Every run, its cost and what it taught us: [LOG.md](LOG.md).

After a run comes back:

```bash
benchmarks/quantbench/render.py results/<run>/out        # pictures; needs playwright, Blender and bwrap
python -m qualms.publish results/<run>/out <run-id> "<title>" <YYYY-MM-DD>
python -m qualms.site                                    # builds _pages to look at locally
```

Question: how much do the quants we serve lose against the original model, on the kind of work we look at
(3D scenes, games, Blender models), and which quant of each model is worth serving?

## Who does what

- **Colab** runs the originals and the quant tiers on one GPU with one llama.cpp build, so only the weights change.
- **The 4070** runs the served profile (Strata, drafting, quantized KV) as its own row, never mixed with Colab speeds.
- **The [Local LLM Leaderboard](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard)** is outside context:
  rough placement, page design ideas, and choosing which quants to try. We do not rerun its agentic benchmarks. One
  Qwen4 FP8 run there produced 49.5M output tokens.

## Engine

llama.cpp for every Colab run, pinned to `e5d71b5` (2026-12-18), f16 KV, no speculative drafting, so a tier differs from the
reference only in its weights. That commit supports all four models; l3ms already used it as the NemoChonk reference.
Its local `b13300` build (`f5b4584`) has no NemoChonk support. chonk.cpp is a fallback for NemoChonk only, used only if
llama.cpp fails to run it, and then for all its tiers.

llama.cpp can have its own model bugs, which every tier would share. If a BF16 result looks weak, check a few prompts against
the official weights in vLLM or Transformers.

Speed comes from settings that leave the maths alone: all prompts at once in parallel slots, a 2,048 prompt batch in the server,
no warm-up, and the next tier downloading while the GPU works. `-ub` shifts KLD slightly, so scoring uses one value for every tier.
The served engines (Strata, PolyStrata, MegaChonk) are separate rows measured on the 4070. Same quant, engine vs llama.cpp,
from the l3ms quality gates (next-token accuracy, both gaps within noise):

| | llama.cpp | As served |
|---|---:|---:|
| Qwen4 IQ3_XXS | 68.05% | 67.76% |
| Muse IQ3_XXS | 66.76% | 66.73% |

## Models and tiers

The first tier is the reference. Leaderboard index in brackets, 95% intervals about +/-6 to 7 points (read 2026-12-22).

| Model | Reference | Tiers |
|---|---|---|
| Muse Glimmer 1.5 30B | BF16, 55.7 GB | UD-Q4_K_XL (69.3), **GSQ-RCO IQ3_XXS, served**, GSQ-RCO IQ2_S. Q8_0 is 77.1 |
| Qwen4 35B-A3B | BF16, 112.8 GB (about 41 GB is the per-layer embedding, kept in RAM) | Q8_0 (60.9), UD-Q4_K_XL (58.7), **GSQ-RCO IQ3_XXS, served** (60.1), GSQ-RCO IQ2_S (51.2) |
| Gemma 4 26B-A4B (added 2026-12-23) | BF16, 50 GB | UD-Q4_K_XL of the QAT weights, **served**, and UD-IQ3_XXS of the normal weights, so this pair also differs in training |
| Inkling 2 Mini | Native NVFP4/MXFP8 (20 GB) as the 17.6 GB NVFP4 GGUF. BF16 is only an upcast | UD-Q4_K_XL (45.6), **GSQ-RCO IQ3_S, served**, GSQ-RCO IQ2_S |
| NemoChonk Nano 95B | Native MXFP4 (63 GB) as the 53.4 GB MXFP4 GGUF, close to the served file | UD-IQ3_XXS, UD-IQ2_XXS. Last, if units remain |

The leaderboard has no BF16 rows, and no rows for our Muse and Inkling quants.

## Where each run goes

The point is choosing a local quant, so the original is a yardstick, not a contestant: one token-level run and one round of
builds per model. Later rounds are quants only.

| Run | Machine |
|---|---|
| Originals (Muse BF16, Qwen4 BF16) and all of NemoChonk | G4: they do not fit in 24 GB |
| Quants with up to about 13.5 GB on the GPU | T4, which has been granted every time so far. First pairs of Muse, Inkling, Qwen4 and Gemma 4 |
| Quants that fit in 24 GB | L4 or G4, whichever gives more tokens per CU. The 4070 only as a fallback |

By memory bandwidth the G4 should give about 1.4x more tokens per CU than the L4 (about 1,600 vs 300 GB/s, 10 vs 2.7 CU/h),
but small quants may not use all of it. Measure it: run Muse IQ3_XXS on both and record tokens per CU.
Token-level scores for one model all come from the same GPU as its reference.

## Tests

1. **Token level:** `llama-perplexity` KLD, top-1 agreement and PPL against the reference, f16 KV, 8 x 1,024 tokens of the
   repo corpus, plus a rerun of the reference as the noise floor. Cheap, and the only layer precise enough to rank close quants.
2. **Build prompts, same text and sampling for every tier:** VoxelBench castle, cyberpunk train, CRTBench detailed Mario,
   Blender lighthouse ([`blenderbench`](../blenderbench/README.md)). One sample in the pilot, three for the real comparison.
   Graded locally: opens cleanly, screenshot, input response, then blind picks. The Blender script is model-written code,
   so [`render.py`](render.py) runs it in a sandbox without network or access to the home folder.
3. **Existing l3msbench tasks** (Home Assistant agent, prose, long-context needles) against the same server, once 1 and 2 work.

Three samples show large differences only. A small gap in build quality is an impression, not a result.

## Stages

1. **Run the model.**
   - [x] Fix the l3ms runner (failed jobs return their results, CU cap, VM shutdown timer), tested on a T4.
   - [x] Build llama.cpp for L4 and G4 on an L4. An A100 needs another build with `CUDA_ARCHS=80`.
   - [x] Pipeline smoke test on an L4 with a tiny model (now `campaigns/smoke.json`).
   - [ ] Muse BF16 on a G4: record the real CU/h, RAM and disk. Queued, no G4 free so far.
2. **Muse tiers** in the same session, one sample per prompt.
3. **Qwen4**, then **Inkling**, then **NemoChonk**, with the settings the pilot supports.
4. **Three samples** for the tiers worth a closer look. The served profiles on the 4070 are optional and come last.
5. **Compare page** on the qualms site (covers part of #9). [x] Blind pairs, reveal, vote tally and a token-level table.
   [ ] Intervals, and picking two tiers by hand.

## Budget

Colab bills compute units (CU) per hour: T4 1.32 and L4 2.73 (measured), G4 about 10 (third-party). One round is 16 model
versions x 4 build prompts, about 40 to 50 CU by estimate; the pilot replaces that figure and is capped at 20 CU.
Run one VM at a time. If no G4 is available, Muse fits an 80 GB A100 and Qwen4 needs Q8_0 as the reference.

## Open questions

- Can we get a G4? Two tries in November and about 30 on 2026-12-22 returned 503. Not confirmed yet whether other hours are better.
- Does Qwen4 BF16 fit a G4 VM's RAM and disk?

## How to run

Everything runs on Colab. The 4070 is a fallback, because the served models already need it. Only rendering and code tests happen at home. Work is split into a **campaign**: a file in
[`campaigns/`](campaigns/) that lists small jobs, the GPUs each may use, and a CU budget.

```bash
cd benchmarks/quantbench
python3 campaign.py status muse-pilot                             # what is done, what is left, CU spent
python3 campaign.py run muse-pilot --until 2026-12-23T02:00       # keep asking for a GPU and working until then
python3 campaign.py collect muse-pilot                            # merge finished work into results/campaigns/muse-pilot/out
python3 render.py ../../results/campaigns/muse-pilot/out          # pictures and code tests, in the sandbox
cd ../.. && python -m qualms.publish results/campaigns/muse-pilot/out <run-id> "<title>" <YYYY-MM-DD>
```

**Without a free PC:** `python3 render_remote.py <the same folder>` does the same on a GitHub machine and brings the results back. It pushes the
builds to a temporary public branch, without the model's reasoning, and deletes the branch afterwards.

**Libraries for code answers** (once): `uv pip install --python /usr/bin/python3 --only-binary :all: --target ~/.cache/qualms/libs numpy scipy pandas matplotlib scikit-learn`

A new model is a short file: `campaigns/base.json` holds the shared settings, and the model's file adds its name, budget, sampling and tiers.
Several campaigns can share one queue, first name first: `campaign.py run muse-pilot inkling qwen4 gemma4`.

- **Refused:** it tries the next GPU, then the next job, then waits and starts over. Refusals cost nothing.
- **Interrupted:** builds that came back are kept, and only the missing ones run again. Stop and rerun it at any time.
- **Failing:** a job is given up after three failed or partial attempts. A lost connection doesn't count as one.
- **Budget:** no job starts once the campaign's CU are spent, and each job has its own cap for all its attempts together. Every attempt is in
  `results/campaigns/<name>/ledger.jsonl`, with its log beside its results.
- **More samples:** a tier's `n` is how many samples of each task to make, and `first` the number of the first one. A second set is `"first": 1`.
- **Big jobs:** a job with `min_cu` starts only if that much budget is left, so leftovers are not spent on a run that cannot finish.
- **Scores:** a token-level score needs the original and the quants in one session, so those stay in one job.

A job can run any task in [`tasks/`](../../tasks/) by its id (`"prompts"`):

| Suite | What happens to the answer |
|---|---|
| build | Saved as a page or Blender script, rendered at home in the sandbox |
| code | `render.py` runs the Python with its test, at home in the same sandbox, without network. `correct` needs an expected answer; otherwise it is only marked `runs` |
| reasoning, writing | Published as text. A few have automatic checks (`must`, `must_not` in the catalog); a person judges the rest |

[`jobs/tune.py`](jobs/tune.py) compares server settings on a GPU. Only settings that leave the model's choices alone belong there.
A tier with a `"draft"` file uses that drafter: it suggests tokens, and the model still decides every one.

llama.cpp is built once per version and GPU type, then listed under `packages` in the campaign:

```bash
tar -C benchmarks/quantbench/jobs -czf /tmp/b.tgz build-llama.sh
COLAB_HIGH_MEM=1 COLAB_MAX_CU=2 ~/repos/l3ms/maintenance/colab/run-job.sh pro CPU /tmp/b.tgz 'CUDA_ARCHS="75;80" bash build-llama.sh <commit>' results/llama-build-75-80
```

The runner stops at a CU cap, returns partial results after a failure, and the VM has its own shutdown timer.
