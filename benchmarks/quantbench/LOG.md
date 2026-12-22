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
| llama.cpp `e5d71b5`, L4 and G4 | L4 | Running | |
| Pipeline smoke test, Qwen3-0.6B | L4 | Queued after the build | |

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
- Measured rates: T4 1.32 CU/h, L4 2.73 CU/h (2.33 in November).
- At roughly 20 t/s per slot, a 25 minute limit would have cut Muse BF16 off at about 30,000 tokens. It is now 45 minutes.
