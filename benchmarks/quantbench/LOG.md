# quantbench log

Newest first. CU is Colab compute units. Costs are estimates (hourly rate x time), because Colab's balance lags.

## 2026-12-22

| Run | GPU | Result | CU |
|---|---|---|---:|
| Runner test, job set to fail | T4 | Pass: exit code 7 returned, 50 MB file intact, VM released | <0.1 |
| VM shutdown timer | T4 | Pass: VM released itself with the client still waiting | <0.1 |
| llama.cpp `f5b4584` | L4 | Stopped on purpose: no NemoChonk support in that commit | 0.36 |
| llama.cpp `e5d71b5`, 3 GPU types | L4 | Compiled in 29 min, but the 490 MB package was lost on the way back | 1.37 |
| Transfer test, 100 MB each way | T4 | Pass: hashes match | ~0.1 |
| llama.cpp `e5d71b5`, L4 and G4 | L4 | Pass: 20 min, 117 MB package returned intact | 1.04 |
| Pipeline smoke test, Qwen3-0.6B | L4 | Failed: scoring BF16 worked, model server could not start | 0.08 |
| Smoke test again, new port | L4 | Pass: download, score, generate and return for both tiers in 47 s | 0.12 |
| Muse pilot: BF16, UD-Q4_K_XL, GSQ-IQ3_XXS, GSQ-IQ2_S (score only) | G4 | Waiting since 17:06. Refused on every try up to 21:15, then moved to the `muse-pilot` campaign | 0 |
| Size and price check | A100, high memory | Refused 3 times around 21:20 | 0 |
| Framework test: Muse GSQ-IQ3_XXS, four builds | L4 | Refused 5 times between 21:27 and 21:48. Moved to the `muse-pilot` campaign | 0 |
| Can we get any GPU? | T4 | Pass: granted in 3 s, 15 GB of VRAM, 2 vCPU, 12 GB of RAM | <0.1 |
| Can a machine without a GPU build llama.cpp? | CPU, high RAM | Granted in 4 s: 8 vCPU, 50 GB of RAM, no CUDA compiler, so the build installs it | <0.1 |
| llama.cpp `e5d71b5`, T4 and A100 | CPU, high RAM | Failed after 4 min: an NVIDIA header package was missing | 0.02 |
| Same build, packages fixed | CPU, high RAM | Pass: 33 min at 0.26 CU/h, 119 MB package | 0.14 |
| `smoke` campaign, Qwen3-0.6B | T4 | Pass on the second attempt. The first lost its connection and was retried by itself | 0.03 |
| `muse-pilot` campaign: Muse GSQ-IQ3_XXS, four builds | T4 | Castle and train finished; Mario and lighthouse hit the 110 min limit and started over. 7.2 t/s per build, two at a time. One dropped connection, recovered | 2.47 |
| Same job, the two unfinished builds | T4 | Started 01:13. Lighthouse finished: 30,049 tokens at 7.3 t/s. Mario finished: 36,440 tokens at 7.4 t/s | 1.88 |
| Speed test, 8 server settings (`jobs/tune.py`) | T4 | Pass, see the table below | 0.41 |
| `iq3-text`: 22 reasoning, writing and code tasks, 4 at a time | T4 | 21 of 22 answered at 5.5 t/s each, then the 2 CU cap ended it | 2.00 |

Local renderer test (no Colab): a Blender cube and a Three.js cube both rendered correctly. A script that tried to reach the
internet and the home folder could do neither, and a page's request to a local network address was blocked.

Smoke scores, to show the scoring works and not as a result: Qwen3-0.6B Q4_K_M against BF16 gave KLD 0.053 and 88.9% top-1
agreement. BF16 against itself gave 0 and 100%.

Muse IQ3_XXS builds, one sample each, so impressions only:

| Build | Result |
|---|---|
| Voxel castle | Works. Towers, moat, drawbridge, birds, night mode |
| Detailed Mario | Works. The headless check lost a life within seconds; not played by hand yet |
| Cyberpunk train | Runs without errors. No train in the screenshots checked, and the panel overlaps other text |
| Blender lighthouse | Failed: the script uses `ShaderNodeColorRamp`, which Blender does not have (`ShaderNodeValToRGB` is the real name) |

Muse IQ3_XXS short tasks, one sample each, 21 of 22 answered (the cap ended the last one):

| Suite | Result |
|---|---|
| Reasoning, 6 | All final answers right, read by hand |
| Writing, 4 | All pass their rule checks. Prose not judged yet |
| Code, 11 | All run. The 9 with an expected answer are correct; `decision_tree` and `weighted_interval_scheduling` have none yet |

These tasks look too easy to separate the tiers on their own: the smallest quant tried already gets everything checkable right.

Muse IQ2_S builds, one sample each (12:38, 68 min, 1.49 CU, 4 at a time with the drafter, 27 t/s in total, peak VRAM 13.8 GB):

| Build | Tokens | Result |
|---|---:|---|
| Voxel castle | 20,513 | Works. Towers, moat, bridge, village, birds, night and rain |
| Cyberpunk train | 23,147 | Runs. The chase camera follows a plain pink and black shape, probably the train |
| Detailed Mario | 27,592 | Works. The coin counter overlaps the title |
| Blender lighthouse | 32,285 | Failed: vertices used by index without `ensure_lookup_table()` |

Muse UD-Q4_K_XL builds on an L4 (13:49 to 14:38, 2.19 CU, 4 at a time without a drafter, about 13 t/s each, peak VRAM 18.4 GB): voxel castle
(23,901 tokens) and cyberpunk train (26,746) finished. Detailed Mario and the lighthouse hit the 45 min limit and are left out, because a
build cut off by our limit says nothing about the model.

All three quants are on the Compare page as `2026-12-23-muse-pilot`. In both Mario builds the headless check loses a life because nobody moves
Mario out of the Goomba's way, which is not a fault.

T4 speed test, Muse IQ3_XXS, f16 KV, 400 tokens per answer, one run per setting:

| Setting | Total t/s | Peak VRAM |
|---|---:|---:|
| 1 answer | 8.2 | 10.8 GB |
| 1 answer, DFlash 2 drafter, 4 tokens | 11.1 | 12.3 GB |
| 2 answers | 16.7 | 11.5 GB |
| 2 answers, sampling on the GPU | 16.3 | 11.5 GB |
| 2 answers, 2 CPU threads | 16.5 | 11.5 GB |
| 2 answers, drafter, 3 tokens | 13.8 | 13.0 GB |
| 4 answers | 22.1 | 11.5 GB |
| **4 answers, drafter, 3 tokens** | **30.5** | 13.1 GB |

Four answers with the drafter is fastest: 38% more than without it. The first reading of this test left the drafter out, because
that last setting had not finished. The drafter was slower with 2 answers and faster with 1 and 4, which is not explained, and each
setting ran once. The first `iq3-text` job runs without it; any later attempt uses it.

**Decisions**

- llama.cpp for every tier, one pinned commit. `e5d71b5` supports all four models, so chonk.cpp is not needed.
- Originals run once per model as the yardstick. Later rounds are quants only.
- G4 against L4 for small quants is decided by measured tokens per CU, not by bandwidth on paper.
- Colab only (2026-12-23). The 4070 is a fallback, because too many models already share it. Work goes through `campaign.py`: small jobs, any GPU
  that fits, nothing run twice, one CU budget.
- Muse no longer runs on the T4: about 14 t/s in total and 40,000 tokens per CU is too slow for builds that think for 20,000 tokens
  or more. The T4 stays for smoke tests and smaller models.
- Muse comes first, within 20 CU. A full round of all four models waits for its real cost and a separate budget.
- A drafter is allowed: the model still decides every token. KV type and sampling stay fixed.
- A job's CU cap covers all its attempts. It used to apply to each attempt, so the IQ3 builds will pass the planned 3 CU.
- qualms is qualitative first: blind votes with reasons, all samples shown.

**Next**

G4, A100 and L4 were refused more than 80 times in a row between 04:43 and 11:25 on 2026-12-23, so IQ2_S ran on a T4 to give a first pair.

1. Campaign until 14:30 on 2026-12-23: L4, G4 or A100 for builds and the full-size run, a T4 for the 22 short tasks (cap 2 CU).
2. Blind picks on the Compare page: IQ3_XXS against IQ2_S. The user sees a visible difference between them (2026-12-23).
3. `second-set` (approved 2026-12-23, cap 5 CU within the 20): the same four builds again with both quants on a T4, to see whether that difference
   holds or was one lucky sample.
4. More models on a T4, one pair of quants each, five builds per quant, cap 4 CU per model. Approved 2026-12-23, 12 CU in total, queued behind `second-set`:

| Campaign | Quants | File size, GiB | Settings |
|---|---|---:|---|
| `inkling` | GSQ IQ3_S, GSQ IQ2_S | 10.6, 8.4 | Reasoning effort `xhigh`, as its maker measured it |
| `qwen4` | GSQ IQ3_XXS, GSQ IQ2_S | 14.5, 12.5 | Top-k 20. The 20.3 GiB n-gram table and the token embedding stay out of VRAM |
| `gemma4` | QAT UD-Q4_K_XL, UD-IQ3_XXS | 13.3, 10.6 | Top-k 64, thinking on |

The fifth build is the open-ended Super Mario (`super_mario`), one sample per version, also added to Muse's `second-set`, and for UD-Q4_K_XL as
`q4-open-mario` (L4, cap 1.5 CU, within Muse's 20). Its prompt says
"a single file" without naming a format, so an answer may not be a web page.

NemoChonk's smallest quant is about 21 GiB, so it needs an L4 or better.

Existing local builds added as their own run: open-ended Mario by NemoChonk (32 turns, about 75,000 tokens) and Qwen4 (7 turns, 14,395), both
made in the Pi agent with self-testing and a compressed KV cache. They are not single answers, so they stay out of the quant comparison.

Jobs not yet started use `game_spec`, an original platformer, instead of the two Mario prompts. `q4-open-mario` is dropped.

Q4's castle and train now have pictures, made by the GitHub render job (`render_remote.py`, 7 min for five builds). It agreed with home on
three known builds: one failed lighthouse, one castle and one code answer.

Muse's second set (T4, 5 at a time with the drafter, 189 min, 4.16 CU; Muse is at 18.39 of 20): 9 of 10 answers finished. IQ2_S hit the
40,000-token limit on open-ended Mario. IQ2_S: castle and train work. IQ3_XXS: the train hangs on its loading screen (a null canvas in its
code), and the castle has no picture because our screenshot timed out. Both lighthouses fail with a wrong Blender call. The four Mario
builds are kept in results/ and not published.

Inkling's first job failed twice before any answer: 5 slots need 7.5 GiB of f16 KV cache (1.5 GiB each) on top of the model. Now 2 slots.

Evening of 2026-12-23, four builds per version (castle, train, `game_spec`, lighthouse):

- **Gemma 4** (L4, 4 slots, 9 min, 0.54 CU): 8 of 8 answers finished in 4,000 to 7,300 tokens, about 32 t/s each. Q4 (QAT): train and platformer
  load, castle is an empty sky (`color.clone is not a function`). IQ3_XXS: castle (mostly lost in fog), train and platformer load. Both lighthouses fail.
- **Qwen4** (L4, 4 slots, 41 min, 2.07 CU): 6 of 8 finished. Castles and trains work in both. IQ2_S's platformer has a syntax error. IQ3_XXS's
  works but drew a Mario lookalike, so the task is not published for Qwen4. Both lighthouses used all 45,000 tokens on thinking.
- **Inkling** (T4, 2 slots, 161 min, 3.55 CU, 3.76 with the failed starts): 0 of 8 finished. With effort `xhigh`, six hit 45,000 tokens, five of them
  still thinking, and two hit our time limit. No sign of looping. Not published: it measures our settings, not the quants.

**Lessons**

- `xhigh` thinking needs far more than 45,000 tokens on Inkling. Try one build at a lower effort before a full job.
- `game_spec` asks for pipes, coin blocks and stomping, and models answer with Mario. An original theme needs a new task that names one.

- Before a new model's first job, add up the model file, the KV cache for all slots and about 0.4 GiB, and compare with 14.8 GiB on a T4.
  By that sum, Qwen4 IQ3_XXS (14.5 GiB) and Gemma 4 Q4 (13.3 GiB) don't fit on a T4.

- No renders on the home PC any more (2026-12-23): it only serves models. Builds without pictures run live on the Compare page. Pictures and
  code tests need another machine.
- Give four Muse builds on an L4 at least 70 minutes. 45 was too short for two of them.

- `colab exec` gives up after 30 seconds without output, so jobs run detached on the VM and are polled.
- `colab status` exits 0 even when the VM was refused. Check `colab sessions` instead.
- An L4 was refused while a T4 was active. Cause not confirmed; run one VM at a time.
- Connections drop during long jobs. Packing and transfer need retries as much as the job does: the lost build came from
  a single unretried step that also hid its error, so its exact cause is unknown.
- A CPU machine builds llama.cpp for about a seventh of the L4's cost, but needs CUDA's compiler, headers and a stand-in for the
  driver library installed first.
- T4 speed is flat from the first token to the 27,000th, so long outputs are not what makes it slow.
- A finished build took 20,000 to 30,000 tokens on Muse, mostly thinking. Plan time limits for that: two builds per T4 job.
- Model repos change under us: the Muse GSQ repo was updated between two jobs. The IQ3_XXS file was identical (same hash), only the
  README and a drafter we don't use changed. Every result records the repo revision, so this can be checked.
- Colab does not allow `unshare`, so the code tests of the first `iq3-text` job never ran and every answer was marked failed. Those marks
  are ignored. Code answers are now tested at home in the Blender sandbox. When every answer fails, suspect the checker.
- `knapsack_dp_recovery` only accepted a dictionary, which the task never asks for, so it failed a right answer. It now takes any
  clear format. Read every failed answer before counting it.
- Qwen4 does fit a T4 in the GSQ files. The other repos put its n-gram table inside the model file, which hid that.
- Wait for the last setting of a speed test before choosing.
- Port 8080 is already in use on a Colab VM. The model server now uses 18089, and a server that dies is reported at once.
- Shared libraries and two GPU types instead of three cut the llama.cpp package from 490 MB to 117 MB.
- G4 capacity is not guaranteed on Pro. Refused requests cost nothing.
- In the evening of 2026-12-22 G4, L4 and large A100 were all refused with 503 while a T4 came at once. An L4 had been
  granted that afternoon. Whether this is a shortage or a limit on the account is not known.
- Muse BF16 is 51.9 GiB and needs about 55 GiB with its working memory; Q8_0 is 27.6 GiB, so neither fits a 24 GB L4.
- This Muse job was packed before the task library existed, so its output will lack a `prompts/` folder. Copy the four files from
  `tasks/build/` into it before publishing. The text is identical. Later jobs carry their prompts.
- Rendering uses this machine's CPU, so it waits until no benchmark holds the GPU slot.
- Measured rates: T4 1.32 CU/h, L4 2.73 CU/h (2.33 in November).
- At roughly 20 t/s per slot, a 25 minute limit would have cut Muse BF16 off at about 30,000 tokens. It is now 45 minutes.
