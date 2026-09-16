# Qwen3.8-Flash-Next — Benchmark & Testing Notes

Comprehensive record of operational tests, sampling parameter investigations, reasoning budget dynamics, and coding evaluations on **`Qwen3.8-Flash-Next`** via `llama-swap`.

---

## 1. Hardware & Model Architecture

* **Host:** `yeti-cachy` (Intel Core i5-12600K, NVIDIA RTX 4070 12.28 GiB, 64 GB DDR5-5600 MT/s, Gen4 NVMe).
* **Router:** `llama-swap` listening on port `8080` (Localhost, LAN `192.168.0.36:8080`, Tailscale `100.110.126.24:8080`).
* **Quantization:** AtomicChat AD-4.27bpw-Q4_K_M-M64 with SSD offloaded PLE (per-layer token embeddings / n-gram routing table). Fast memory footprint ~54.5 GB.
* **Evaluated Tiers:**
  1. **MTP Tier (`qwen38-flash-next-mtp`):** Daniel Han PR #28243 (`d1a92352c` on master `b78a39a2f`) paired with compact `mtp-Qwen3.8-Flash-Next-shared-Q4_K_M.gguf` (1.78 GB head). Context window capped at **16k** (`-c 16384`) to fit the 12 GB VRAM envelope at `-ncmoe 45` (11.78 GB VRAM). Sustained decode: 20.4–21.9 t/s.
  2. **Gold Tier (`qwen38-flash-next`):** Upstream master (`b78a39a2f`), unsloth mmproj-free, conservative ngram-mod speculative decoding. Huge **64k context window** (`-c 65536`), 10.4 GB VRAM baseline. Sustained decode: ~17.5–19.3 t/s.

---

## 2. Official Sampling Profiles

`Qwen3.8-Flash-Next` is a hybrid thinking model with dual recommended operational profiles:

| Parameter | Thinking Mode (Default) | Instruct (Non-Thinking) Mode | Notes / Impact |
| :--- | :--- | :--- | :--- |
| **Temperature** | **`1.0`** | **`0.7`** | Dropping temp to 0.3 in thinking mode dramatically inflates deliberation length. |
| **Top-P** | **`0.95`** | **`0.80`** | Nucleus sampling cutoff. |
| **Top-K** | **`20`** | **`20`** | Retains top 20 candidate logits. |
| **Min-P** | **`0.0`** | **`0.0`** | Disabled by default. |
| **Presence Penalty** | **`0.0`** | **`1.5`** | Essential in non-thinking mode to prevent output repetition loops. |
| **Repetition Penalty** | **`1.0`** | **`1.0`** | Unmodified. |
| **Reasoning Effort** | **`xhigh`** (default) | `none` / `off` | Available levels: `minimal`, `low`, `medium`, `high`, `xhigh`, `max`. |
| **Context Window** | Up to **262,144** | Up to **262,144** | Configured to 64k on gold tier, 16k on MTP tier. |

---

## 3. The Super Mario Benchmark Experiments

### Experiment 1: MTP Tier with Unbounded Reasoning (`max_tokens: 15000`, `temp: 0.3`)
* **Prompt:** `prompts/super_mario.txt` (minimal, open-ended: *"Write a complete, playable Super Mario clone in a single file. Include running, jumping physics, platforms, blocks, and enemies."*)
* **Configuration:** `qwen38-flash-next-mtp`, `reasoning_budget_tokens: -1`, `max_tokens: 15000`, `temperature: 0.3`.
* **Execution Time:** 859.16 seconds (~14 minutes 19 seconds) @ 17.56 t/s.
* **Outcome:** **The Infinite Deliberation Trap.**
  - **Reasoning Tokens:** 15,084
  - **Content Tokens:** 0
  - **Result:** Truncated at the `max_tokens` ceiling before ever closing the `</think>` tag.
* **Artifact Analysis (`runs/mario_mtp/thinking.md` - 43.6 KB):**
  - The model did not loop or hallucinate. Instead, it experienced extreme scope creep:
    - Designed two complete worlds (World 1-1 Day and World 1-2 Underground with pipe warps).
    - Designed Koopa Troopa shell-sliding physics that kill other enemies.
    - Designed Super Mushrooms and Fire Flowers with bouncing fireballs.
    - Hand-wrote 12×16 raw pixel art matrices for Mario and enemies in ASCII palettes.
    - Synthesized custom chiptune music tracks via Web Audio API.
  - It began pre-writing the JavaScript codebase directly inside thought, exhausting its runway.

### Experiment 2: Gold Master Tier with Unconstrained Context (`64k ctx`, `temp: 0.3`) — COMPLETED
* **Objective:** Give the model complete runway to test if it naturally terminates thought without a forced cutoff.
* **Configuration:** `qwen38-flash-next` (Gold 64k ctx), no `max_tokens` limit, no `reasoning_budget` limit, `temperature: 0.3`, socket timeout 3600s.
* **Final Benchmarks:**
  - **Total Generation Time:** **3,540.68 seconds (59m 0.68s)**
  - **Total Tokens Emitted:** **60,221 tokens** (single contiguous inference stream!)
  - **Reasoning Tokens:** **29,455 tokens**
  - **Content (Code) Tokens:** **30,766 tokens**
  - **Sustained Decode Speed:** **17.01 tokens/sec** across the entire 1-hour session.
  - **Generated Output:** 1,248 lines (70.8 KB) of dense, self-contained HTML/JS in [`runs/mario_gold/mario.html`](file:///home/kchauhan/repos/qualms/runs/mario_gold/mario.html).
* **Architecture & Mechanics Delivered:**
  - **Arcade Bezel & Title Screen:** Animated marquee bulb border, live CRT/HUD styling, and on-screen touch buttons for mobile.
  - **Multi-Level Engine:** Level 1 (Overworld) AND Level 2 (Underground with pipe warp mechanics!).
  - **Entity System:** Small Mario, Super Mario (growth animation), Fire Mario (bouncing fireballs!), Star Mario (invincibility flashing).
  - **Enemies:** Goombas (stomping / squishing), Koopa Troopas (kickable shells that wipe out enemies), and Piranha Plants emerging from pipes.
  - **Sound Synthesizer:** Multi-track polyphonic chiptune music engine + 8-bit sound effects via Web Audio API oscillators.
  - **The Minor Bug:** In the raw generation, a single variable collision occurred between `const R` (DOM element lookup) and `function R` (rectangle drawing helper), throwing a syntax error. Once patched (`R` → `UI`), the game runs 100% cleanly in the browser. Raw output is preserved in `mario_raw.html`.

---

## 4. Key Findings & Engineering Takeaways

1. **The Low-Temperature Deliberation Loop:**
   Lowering temperature to `0.3` on thinking models suppresses the entropy required to reach confidence closure. The model becomes hyper-obsessive, second-guessing every calculation and pre-writing code in thought. The official `temp: 1.0` is critical for healthy, bounded deliberation.
2. **Role of `--reasoning-budget`:**
   `llama-server`'s `--reasoning-budget N` is a vital operational safeguard for production workloads. When set (e.g. `2500` or `4000`), the server injects an end-of-thought token once the budget is exhausted, preventing the model from burning its entire context window inside `<think>`.
3. **64k Context Stability:**
   The upstream master binary (`b78a39a2f`) sustained ~18 t/s across 40,000+ tokens with zero memory thrashing, proving the PLE-on-SSD offload architecture remains robust under deep context saturation.

---

## 5. Comparative Baseline: "Paul Allen's Card"

* **Location:** [`runs/paul_allen/mario.html`](file:///home/kchauhan/repos/qualms/runs/paul_allen/mario.html)
* **Architecture:** Zero external assets, pure HTML5 Canvas + Web Audio API.
* **Features:**
  - Full NES audio synthesizer (jump sweep, B5→E6 coin chime, stomp thud, bump, death jingle, victory fanfare).
  - Authentic physics: coyote jump buffer (6 frames), variable jump height on key hold, horizontal acceleration and sprint on `Shift`.
  - World 1-1 tilemap: 120 columns wide, 4 pipe heights, question blocks with coins/score, gaps, pyramid stairs, flagpole, and castle.
  - Multi-frame procedural pixel art for Mario, Goombas, clouds, and bushes.
  - Playable immediately in any browser at 60 FPS.

---

## 6. Curated Benchmark Prompts Added

* **Game Engines & Systems (`prompt_sets/game_engines.yaml`):**
  - `prompts/super_mario.txt`: Minimal open-ended platformer test.
  - `prompts/super_mario_detailed.txt`: Strict specifications (AABB resolution, seam-snagging, variable jump, Goomba squash).
  - `prompts/gta_procedural_city.txt`: Procedural 3D city in Three.js (traffic, pedestrians, day/night cycle, third-person controller).
  - `prompts/wolfenstein_raycaster.txt`: Pure canvas DDA raycaster with fish-eye cosine correction.
  - `prompts/tetris_srs.txt`: Tournament Tetris with official 5-point SRS wall kick tables and 7-bag randomizer.
  - `prompts/software_3d_rasterizer.txt`: Software Z-buffer and triangle rasterization without WebGL.
  - `prompts/lock_free_ring_buffer.txt`: Production C++17 SPSC queue with explicit memory order acquire/release fences.
* **Reasoning & Logic Traps (`prompt_sets/reasoning_traps.yaml`):**
  - `prompts/vegetarian_wolf.txt`: Mutated River Crossing (wolf eats cabbage, cabbage must cross first).
  - `prompts/monty_fall.txt`: Ignorant host Bayes Theorem ($P = 1/2$, switching offers no advantage).
  - `prompts/sally_sisters.txt`: Family relation graph resolution (Sally has 1 sister).
  - `prompts/lipogram_no_e.txt`: Strict negative constraint (4 sentences with zero 'e' tokens).
  - `prompts/modular_arithmetic_7_2026.txt`: Discrete math cycle reduction ($7^{2026} \equiv 49 \pmod{100}$).
  - `prompts/python_closure_binding.txt`: Late binding closure trap (`[13, 13, 13, 13]`).
  - `prompts/freezer_spoon_physics.txt`: Thermal equilibrium (-18°C) vs thermal conductivity.

---

### Experiment 3: Gold Master Tier at Official Spec (`temp: 1.0`, `64k ctx`)
* **Objective:** Test if higher entropy (`temperature: 1.0`) shortens the deliberation phase compared to the 29,455 tokens spent at `temp: 0.3`.
* **Configuration:** `qwen38-flash-next`, `temperature: 1.0`, `top_p: 0.95`, `top_k: 20`, unbounded budget.
* **Findings:**
  - **Reasoning Tokens:** **33,214 tokens** in 1,839.49 seconds (~30m 39s) @ 18.06 t/s.
  - **Behavioral Analysis (`runs/mario_temp1/thinking.md` - 98.4 KB):**
    - You were completely right: *"Qwen likes to think so it will continue to think."*
    - The ultra-long deliberation is **intrinsic to Qwen's thinking policy** on unconstrained game development prompts, not merely an artifact of low temperature.
    - At `temp: 1.0`, its ambition expanded even further: by token 30,000, it was manually hand-calculating **5×7 bitwise hexadecimal bitmap font matrices** for every individual ASCII character (`'A': 0x7E, 0x11, 0x11, 0x11, 0x7E`, `'B': 0x7F, 0x49...`) to render retro text from raw bitfields without browser font calls.
  - **Takeaway:** For production workflows where a human or agent wants output within 5–10 minutes, bounding the thinking trace via `--reasoning-budget 3000` or `reasoning_effort: medium` is mandatory to prevent it from designing an entire operating system from scratch inside `<think>`.

---

### Experiment 4: Gemini 2.5 Pro — Standard Pass (The "Satisficing Trap")
* **Model:** Gemini 2.5 Pro (Standard zero-shot pass).
* **Prompt:** `prompts/super_mario.txt` (Zero-shot minimal).
* **Generated File:** [`runs/subagent_pro/mario.html`](runs/subagent_pro/mario.html) (original baseline, 265 lines, 8.5 KB).
* **Outcome:**
  - Satisfied prompt literally in under 5 seconds: red square, green platforms, yellow question blocks, brown patrolling enemies.
  - Zero camera scrolling, zero audio, solid colored boxes.
  - **Rating: 3.5 / 10.** Demonstrates the baseline failure mode of standard effort: literal compliance without self-directed domain modeling.

---

### Experiment 5: Gemini 3.8 Flash — Full Deliberation Effort
* **Model:** Gemini 3.8 Flash (Full thinking effort).
* **Prompt:** `prompts/super_mario.txt` (Zero-shot minimal).
* **Generated File:** [`runs/subagent_pro/mario.html`](runs/subagent_pro/mario.html) (2,628 lines, 74.8 KB).
* **Outcome & Performance:**
  - **Audio:** 9.5 / 10. Web Audio synthesis with bandpass-filtered noise generator for NES percussion, Overworld & Starman BGM, comprehensive SFX.
  - **Physics:** 9.5 / 10. Sub-pixel integration, 14-frame variable jump, skid mechanics with directional dust particles, crouch sliding.
  - **Shell Mechanics:** 9.0 / 10. Stomped Koopas retreat to shells, kicked shells slide at high speed, bounce off obstacles, and wipe out enemy chains with floating score text.
  - **Art & Aesthetics:** 6.5 / 10. Smooth animation frames, but Mario's face sprite layout is slightly derpy/cursed compared to authentic NES. Lacks Qwen's CRT scanline post-processing.
  - **Bug Count:** 1. Uncaught `TypeError` in `drawTiles()` on frame 0 due to uninitialized `this.levelMap = []`. Fixed by initializing `this.levelMap = buildLevelMap()`.
  - **Rating: 9.0 / 10 (Post-patch: 9.2 / 10).**

---

---

### Experiment 6: GPT-6 Astra — Light Reasoning Mode ("Super Meadow")
* **Model:** GPT-6 Astra (Light reasoning mode).
* **Prompt:** `prompts/super_mario.txt` (Zero-shot minimal).
* **Generated File:** [`runs/astra_light/mario.html`](runs/astra_light/mario.html) (102 lines minified, 21.7 KB).
* **Key Innovations:**
  - 120 Hz accumulator fixed-timestep physics loop.
  - Bespoke 16:9 indie art style ("Super Meadow") with soft pastel gradients and a hillside cottage finish.
  - Sub-pixel inertia, coyote time (0.10s), jump buffering (0.13s), screen shake, checkpoint at x=3600.
  - **Bug Count: 0.**
  - **Rating: 8.6 / 10.** Avoided the 2.5 Pro satisficing trap completely; delivered an elegant, zero-bug game in seconds.

---

### Experiment 7: GPT-6 Astra — High Reasoning Mode ("Three Worlds Arcade Edition")
* **Model:** GPT-6 Astra (High reasoning mode).
* **Prompt:** `prompts/super_mario.txt` (Zero-shot minimal).
* **Generated File:** [`runs/astra_HIGH/mario.html`](runs/astra_HIGH/mario.html) (204 lines minified, 37.5 KB).
* **Key Innovations:**
  - **Three Complete Distinct Worlds:** World 1-1 (Mushroom Meadow daytime), World 1-2 (Sunset Steppes twilight dusk), World 1-3 (Starlight Summit midnight with moon and procedural stars).
  - Harmonic moving platforms oscillating on X and Y with player riding momentum.
  - Turtle stomping into shells with high-velocity kick ricochet clearing enemies.
  - Ceiling clearance checking on mushroom growth to prevent block clipping.
  - Starman 10s invincibility with 3-color palette cycling and glowing particles.
  - Physical lighting checkpoint flags, local storage high-score persistence, toast notifications.
  - **Bug Count: 0.** (Flawless runtime, zero exceptions).
  - **Rating: 9.4 / 10.** The current leader of MarioBench.


