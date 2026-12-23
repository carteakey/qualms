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
| Muse pilot: BF16, UD-Q4_K_XL, GSQ-IQ3_XXS, GSQ-IQ2_S (score only) | G4 | Waiting for a G4 since 17:06, cap 16 CU. Refused about 30 times by 20:30. At about 8 minutes a try, the queue lasts until roughly 02:00 | 0 so far |

Local renderer test (no Colab): a Blender cube and a Three.js cube both rendered correctly. A script that tried to reach the
internet and the home folder could do neither, and a page's request to a local network address was blocked.

Smoke scores, to show the scoring works and not as a result: Qwen3-0.6B Q4_K_M against BF16 gave KLD 0.053 and 88.9% top-1
agreement. BF16 against itself gave 0 and 100%.

**Decisions**

- llama.cpp for every tier, one pinned commit. `e5d71b5` supports all four models, so chonk.cpp is not needed.
- Originals run once per model as the yardstick. Later rounds are quants only, on the 4070 where they fit.
- G4 against L4 for small quants is decided by measured tokens per CU, not by bandwidth on paper.
- qualms is qualitative first: blind votes with reasons, all samples shown.

**Lessons**

- `colab exec` gives up after 30 seconds without output, so jobs run detached on the VM and are polled.
- `colab status` exits 0 even when the VM was refused. Check `colab sessions` instead.
- An L4 was refused while a T4 was active. Cause not confirmed; run one VM at a time.
- Connections drop during long jobs. Packing and transfer need retries as much as the job does: the lost build came from
  a single unretried step that also hid its error, so its exact cause is unknown.
- Port 8080 is already in use on a Colab VM. The model server now uses 18089, and a server that dies is reported at once.
- Shared libraries and two GPU types instead of three cut the llama.cpp package from 490 MB to 117 MB.
- G4 capacity is not guaranteed on Pro. Refused requests cost nothing.
- This Muse job was packed before the task library existed, so its output will lack a `prompts/` folder. Copy the four files from
  `tasks/build/` into it before publishing. The text is identical. Later jobs carry their prompts.
- Rendering uses this machine's CPU, so it waits until no benchmark holds the GPU slot.
- Measured rates: T4 1.32 CU/h, L4 2.73 CU/h (2.33 in November).
- At roughly 20 t/s per slot, a 25 minute limit would have cut Muse BF16 off at about 30,000 tokens. It is now 45 minutes.
