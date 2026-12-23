# What is in the suite, and what comes next

Inventory taken 2026-12-22. Titles and credits live in [`tasks/catalog.yaml`](../tasks/catalog.yaml); update this page when a task is added or retired.

## What we have

| Suite | Count | Judged by | Published on the Compare page |
|---|---|---|---|
| build | 17 tasks | Eye and blind votes; browser checks for two | `game_spec`, `game_open` |
| code | 12 tasks | 9 check an answer, 2 are only marked as running, 1 by hand | none |
| reasoning | 7 tasks | 2 checked automatically, the rest by hand; answer key in [STRESS_TESTS.md](STRESS_TESTS.md) | none |
| writing | 3 tasks | Automatic voice rules, then blind votes | all three |
| agent | 5 cases | Final state of a simulated home or server | none |
| recall | 1 task, at 32k and 128k tokens | Exact match | none |
| fidelity | 1 check per quant | KLD and top-1 agreement with the BF16 model | none (Muse pilot queued) |

The agent and recall cases are still inside [`l3msbench.py`](../benchmarks/l3msbench/l3msbench.py), not in `tasks/`.

### Build

| Kind | Tasks |
|---|---|
| Games | `super_mario`, `mario_detailed`, `game_open` (Mario), `game_spec` (platformer from a spec), `wolfenstein_raycaster`, `tetris_srs`, `gta_procedural_city` |
| 3D scenes | `voxel_castle`, `cyberpunk_train`, `cyberpunk_3d_train`, `blender_lighthouse`, `software_3d_rasterizer` |
| Small animations (Python) | `bouncing_balls`, `rotating_wireframe_cube`, `double_pendulum`, `particle_fireworks`, `conways_game_of_life` |

The Muse pilot uses `voxel_castle`, `cyberpunk_train`, `mario_detailed` and `blender_lighthouse`.

### Code

- **Checks an answer:** `coin_change_greedy`, `coin_change_dp`, `coin_change_dp_recovery`, `knapsack_greedy`, `knapsack_dp`,
  `knapsack_dp_recovery`, `rod_cutting`, `stack_boxes`, `plu_debugging`
- **Only checks that it runs:** `weighted_interval_scheduling`, `decision_tree`
- **By hand:** `lock_free_ring_buffer` (C++)

### Reasoning, writing, agent and recall

- **Reasoning:** `vegetarian_wolf`, `monty_fall`, `sally_sisters`, `lipogram_no_e`, `modular_arithmetic_7_2026`, `python_closure_binding`, `freezer_spoon_physics`
- **Writing:** `prose_specdec`, `prose_ttl`, `prose_backup`, all with the `voice_rules` system prompt
- **Agent:** bedtime routine, garage door open, garage door already closed, a UPS that must not be switched off, a broken llama-swap service
- **Recall:** find one passphrase in filler text

## Weak spots

- Everything in `build` starts from a blank page. Real use is mostly changing something that exists.
- Three Marios, and two train prompts that differ only in small wording. They cost runs without telling us much more.
- The algorithms and puzzles are well known, so models have probably seen many of them.
- Recall uses repeated filler, which is much easier than a real document.
- Nothing uses image input, although several local models accept it.
- Nothing looks for the way quants tend to fail: loops, lost detail and drift late in a long answer.

## What to add

Proposals, not commitments. Order is by how much each would tell us about daily use of a local model.

### First

| Idea | What the model does | How it is judged |
|---|---|---|
| **Change what exists** | Gets a working game or page and one request, such as a second level or a dark theme | Old features still work (browser check), then before and after by eye |
| **Three rounds of feedback** | Builds something, then gets three fixed follow-up requests | Did each request land, did anything break, and which end result you prefer |
| **Long-run stability** | Writes one very long answer, on each quant | Loops, repeats, cut-offs and broken code, counted automatically |
| **Real document** | Answers from a long set of real notes that need two or three facts joined, including one question the notes can't answer | Answer key; inventing an answer is the worst result |

### Next

| Idea | What the model does | How it is judged |
|---|---|---|
| **Page from a brief** | Designs a landing page or small dashboard from a short brief and a data file | Blind votes; numbers on the page must match the file |
| **Drawing in code** | Draws an animal or a machine as SVG, in the spirit of Simon Willison's pelican on a bicycle | Blind votes |
| **Copy a picture** | Rebuilds a page from a screenshot (image models only) | Side by side with the original |
| **Fix a small project** | Finds a bug across several files without being told where | Hidden tests, and how much unrelated code changed |
| **Agent with trouble** | Longer jobs where a tool fails or returns something misleading | Final state, damage done, whether it admits what it couldn't do |
| **More kinds of writing** | A short story, a rewrite that must keep every fact, a plain explanation for a beginner | Blind votes; facts checked against a list |

### Later

- **Pushback:** the request rests on a false claim, or the user is wrong on the second turn. Does the model hold its ground politely?
- **Second Blender scene:** something with moving parts, so one lighthouse doesn't stand for all of 3D.
- **Fresh puzzles:** existing traps with new numbers and rules on every round, so memory doesn't help.
- **A small standard set:** one instruction-following and one coding benchmark, only to check that our results are not wildly off.

## Tidy up first

1. Give `weighted_interval_scheduling` and `decision_tree` a real answer check. On Colab they are now marked `runs`, not `correct`; the old
   `qualms` command still gives them full marks. [x] Stricter `rod_cutting` check.
2. Move the agent and recall cases into `tasks/` (redesign step 4).
3. Run `mario_detailed` and `game_open` by default and leave `super_mario` optional. Keep one train prompt in the default set. Nothing is deleted.
4. Find the missing credits.

## Before a new task goes in

- It shows something the current tasks don't.
- A person can judge it in about a minute, or a check can.
- Two models, or two quants of one model, come out visibly different on it.
- It is run at least three times per model before we draw a conclusion.
- Whoever the idea came from is credited in the catalog.
