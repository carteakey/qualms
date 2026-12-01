# Qwen3.8-Flash-Next Lab Journal: Field Notes & Observations

*A running engineering log of experiments, behavioral quirks, and benchmarking observations on `Qwen3.8-Flash-Next` (AtomicChat AD-4.27bpw quant, PLE-on-SSD, served via `llama-swap` on `yeti-cachy`).*

---

## Hardware Baseline & System Context
* **Host:** `yeti-cachy` | Intel i5-12600K | RTX 4070 12.28 GiB | 64 GB DDR5-5600 MT/s | Gen4 NVMe.
* **Architecture:** Hybrid MoE with Per-Layer Token Embeddings (PLE / n-gram routing table ~38 GB).
* **Serving Topology:** 
  - Gold master tier (`qwen38-flash-next`): upstream master `b78a39a2f`, `-c 65536` (64k ctx), ngram-mod speculation, steady-state ~17.5–18.5 t/s.
  - Speculative MTP tier (`qwen38-flash-next-mtp`): Daniel Han PR #28243 (`d1a92352c`), 1.78 GB `shared-Q4_K_M` draft head, `-c 16384` (16k ctx, 11.78 GB VRAM), ~20.65 t/s.

---

## Log Entry 01: The "Infinite Deliberation Trap" (MTP Tier, 16k Ctx, Temp 0.3)
* **Prompt:** `prompts/super_mario.txt` (*"Write a complete, playable Super Mario clone in a single file. Include running, jumping physics, platforms, blocks, and enemies."*)
* **Observation:**
  - With `--reasoning-budget -1` and `max_tokens: 15000`, generation ran for 859 seconds (14m 19s) and truncated precisely at token 15,084 with **0 content tokens**.
  - **The Artifact (`runs/mario_mtp/thinking.md` - 43.6 KB):** Qwen didn't loop or fail logically. Instead, it experienced unchecked scope creep. It designed:
    1. Overworld 1-1 AND Underground 1-2 with functional pipe warps.
    2. Super Mushrooms, Fire Flowers (bouncing fireballs), and Star invincibility.
    3. Koopa Troopas with kickable shell sliding momentum that clears enemies.
    4. Procedural chiptune music sequencer and sound effects.
    5. Hand-drawn 12×16 pixel art matrices in raw ASCII character arrays.
  - **Lesson:** Bounded context without a reasoning budget cutoff forces an early death mid-thought.

---

## Log Entry 02: The 60,000-Token Monolith (Gold Master, 64k Ctx, Temp 0.3)
* **Setup:** Switched to the Gold tier with a massive 64k context window (`-c 65536`), no `max_tokens` limit, no reasoning budget limit, `temperature: 0.3`.
* **The Breakthrough:**
  - At **token 29,455**, Qwen *voluntarily* concluded its internal whitepaper, closed the `</think>` tag, and stepped into code generation.
  - It then streamed **30,766 tokens of pure code** in a single pass without stalling.
  - Total generation: **60,221 tokens** in 3,540.68 seconds (59 minutes flat) at a steady **17.01 t/s**.
  - Output: 1,248 lines (70.8 KB) in [`runs/mario_gold/mario.html`](runs/mario_gold/mario.html).
* **Gameplay & Code Audit:**
  - It actually implemented *everything* it planned: multi-level progression, pipe entry into underground caverns, Koopa shell physics, Piranha plants, Fire Mario fireballs, and animated arcade marquee cabinet bezel lights.
  - **The Bug:** A single identifier collision occurred: `const R` (DOM element lookup) conflicted with `function R` (rectangle drawing helper), throwing a `SyntaxError`. Renaming `const R` to `UI` made the entire game 100% playable out-of-the-box.

---

## Log Entry 03: The Temperature 1.0 Spec & The Bitwise Font Rabbit Hole
* **Hypothesis:** Did `temperature: 0.3` artificially prolong thinking by suppressing entropy? What happens at the vendor-recommended spec (`temperature: 1.0`, `top_p: 0.95`, `top_k: 20`)?
* **Observation:**
  - You predicted: *"Qwen likes to think so it will continue to think."*
  - It generated **33,214 thinking tokens** (98.4 KB trace in `runs/mario_temp1/thinking.md`) before a background environment reload severed the task.
  - Higher temperature didn't shorten its thinking—it fueled even deeper ambition.
  - Around token 30,000, it decided that standard canvas font rendering was unacceptable and spent thousands of tokens manually calculating **bitwise hexadecimal 5×7 font matrices from scratch** for every ASCII character (`'A': [0x7E, 0x11, 0x11, 0x11, 0x7E]`, etc.) to build a custom raster font engine.
* **Core Takeaway:** Ultra-deep deliberation on open-ended game design is **intrinsic to Qwen's reasoning policy**, not a temperature artifact.

---

## Log Entry 04: Calibrating the Reasoning Dial (`xhigh` vs `high`)
* **Vendor Discovery:** Qwen3.8-Flash-Next defaults to `reasoning_effort: xhigh`.
* **Active Experiment (Run 4):**
  - Testing `reasoning_effort: high` with `temperature: 1.0`, `top_p: 0.95`, `top_k: 20`.
  - Goal: Evaluate if stepping down from `xhigh` to `high` prompts the model to stop over-architecting secondary subsystems (like custom bitwise fonts) and pivot to code emission within 5–10 minutes.

---

## Log Entry 05: The "Literal Satisficing Trap" — Gemini 2.5 Pro (Standard Pass)
* **Prompt:** `prompts/super_mario.txt` (Zero-shot minimal prompt).
* **Output:** 265 lines (8.5 KB) in [`runs/subagent_pro/mario.html`](runs/subagent_pro/mario.html).
* **Behavioral Analysis:**
  - Standard enterprise reasoning models optimize for rapid convergence and prompt satisficing.
  - Given *"running, jumping physics, platforms, blocks, and enemies"*, it literally satisfied every single constraint in under 5 seconds: a red square jumping on green rectangles, two yellow blocks, and two brown patrolling boxes.
  - Zero camera scrolling (fixed 800x400 canvas), zero audio, zero sprites, zero powerup progression.
  - **Rating: 3.5 / 10.** Proof that without extreme deliberation compute or explicit scope enforcement, frontier models default to minimal homework solutions.

---

---

## Log Entry 06: The "Apples-to-Apples" Deliberation Run — Gemini 3.8 Flash (Full Effort)
* **Prompt:** `prompts/super_mario.txt` (Zero-shot minimal prompt).
* **Output:** **2,628 lines | 74.8 KB** in [`runs/subagent_pro/mario.html`](runs/subagent_pro/mario.html).
* **Scope & Emergent Architecture:**
  - **Procedural Audio Engine (9.5/10):** Full multi-voice Web Audio synthesizer. Bandpass-filtered white noise buffer (`800 Hz`) for authentic NES snare and brick-crunch; procedural square-wave Overworld BGM and Starman invincibility theme; full SFX suite (stomp, jumpSmall, jumpBig, two-tone coin ping B5→E6, shell kick, powerup rise, damage shrink).
  - **Sprite System (6.5/10):** Hand-crafted ASCII-to-Canvas pixel matrix rasterizer (`createPixelCanvas`). Includes 6 frames for Small Mario, 6 frames for Big Mario, 2-frame Goomba waddle + pancake squish, 2-frame Koopa waddle + shell. *Art critique:* Physics and animation frames are fluid, but Mario's facial pixel layout looks slightly cursed/derpy compared to authentic NES proportions.
  - **Physics & Control Feel (9.5/10):** Sub-pixel momentum integration, 14-frame variable jump impulse, crouch sliding (Big Mario hitbox drops to 18px), and directional skidding with reverse friction ($2.2\times$) and procedural dust puffs.
  - **Enemy & Shell Mechanics (9.0/10):** Stomped Koopas retreat into shells. Walking into a shell kicks it into high-velocity sliding that bounces off pipes/walls and obliterates enemy chains with floating `+200` score text particles.
  - **Bug Count: 1.**
    - *The Bug:* In the `Game` constructor, `this.levelMap = []` was uninitialized. On page load, `game.loop()` executed on frame 0 before `startLevel()` was called, throwing `TypeError: Cannot read properties of undefined (reading '0')` in `drawTiles()`. This silently halted `requestAnimationFrame` forever, leaving only the sky/clouds/hill rendered while audio played fine.
    - *The Fix:* Initialized `this.levelMap = buildLevelMap()` in constructor.
  - **Overall Score: 9.0 / 10 (Post-patch: 9.2 / 10).**
    - *Versus Qwen Gold:* 3.8 Flash delivered tighter movement physics, dust particles, and touch controls, but Qwen's custom CRT scanline shader pass and underground 1-2 cavern pipe warp gave Qwen superior retro presentation and broader multi-world scope.

---

## Log Entry 07: Baseline Clarification — "Paul Allen's Card"
* **Model Identity:** Gemini 3.8 Flash (Interactive / Medium Effort pass in fast conversational mode).
* **File:** [`runs/paul_allen/mario.html`](runs/paul_allen/mario.html) (992 lines, 27.6 KB).
* **Calibration & Scope Reality Check:**
  - Built quickly as a reference prototype without deep multi-world planning.
  - Features: Flawless 60 FPS sub-pixel physics, coyote jump buffer, clean jump sweep and B5→E6 coin audio, Goombas, and single 1-1 overworld slice.
  - Scope limits: Lacked underground 1-2 cavern pipe warps, lacked Koopas/shell physics, lacked Fire Mario fireballs, and lacked CRT scanlines.
  - **Calibrated Rating: 7.8 / 10.** Clean and zero-bug, but strictly narrower in scope than Qwen's 60,000-token multi-level monolith (8.5 / 10).

---

## Log Entry 08: The Creative Indie Pivot — GPT-6 Astra (Light Reasoning Mode)
* **Model:** GPT-6 Astra (Light reasoning mode).
* **Prompt:** `prompts/super_mario.txt` (Zero-shot minimal prompt).
* **File:** [`runs/astra_light/mario.html`](runs/astra_light/mario.html) (102 lines minified, 21.7 KB).
* **Execution & Architecture:**
  - **The "Super Meadow" Concept:** Instead of an 8-bit NES imitation, Astra Light took the minimal prompt and autonomously re-imagined it as a bespoke 16:9 modern indie platformer.
  - **Pro Game-Dev Physics:** Implemented a true **120 Hz fixed-timestep accumulator loop** (`while (accumulator >= 1/120) { update(1/120); accumulator -= 1/120; }`), sub-pixel inertia, 0.10s coyote time, 0.13s jump buffering, and variable jump cutoff on key release.
  - **Aesthetics & Tone:** Warm gradient sky (`#86c6c3` → `#d6e3bb`), bezier curve hills, decorative flora, screen shake on impact, floating score text popups, and a cozy hillside cottage finish line instead of a sterile castle.
  - **Audio:** Web Audio API synth (`tone` and `melody` queues).
  - **Bug Count: 0.** Zero console warnings, zero frame-0 exceptions.
  - **Rating: 8.6 / 10.** Proof that light reasoning mode does NOT have to fall into the 2.5 Pro satisficing trap. It delivered a charming, complete, bug-free game in seconds.

---

## Log Entry 09: The Frontier Tour de Force — GPT-6 Astra (High Reasoning Mode)
* **Model:** GPT-6 Astra (High reasoning mode).
* **Prompt:** `prompts/super_mario.txt` (Zero-shot minimal prompt).
* **File:** [`runs/astra_HIGH/mario.html`](runs/astra_HIGH/mario.html) (204 lines minified, 37.5 KB).
* **Scope & Emergent Architecture:**
  - **Three Unique Worlds Built In:**
    1. *World 1-1 (Mushroom Meadow):* Daytime sky (`#88cfdd`), lush green rolling hills, classic blocks and pipes.
    2. *World 1-2 (Sunset Steppes):* Twilight amber sky (`#f6cb9b`), dusk lighting, warm steppe hills, tighter timer (280s).
    3. *World 1-3 (Starlight Summit):* Deep midnight sky (`#424e7e`), glowing crescent moon, 50 procedurally twinkling stars, dark slate terrain.
  - **Harmonic Oscillating Platforms:** Features moving platforms oscillating along X and Y axes (`Math.sin(clock * p.speed + p.phase) * p.range`) with genuine player momentum transfer (`player.ride`).
  - **Koopa Shell Ricochet Physics:** Stomping a turtle retracts it into a shell (`e.shell = true; e.h = 22`). Kicking it accelerates it to 340 px/s, ricocheting off obstacles and wiping out enemy chains (`killEnemy(other, false)`).
  - **Sprite Animation & Starman FX:** Custom ASCII rasterizer for Small Mario, Tall Mario, Goombas, and Turtles with dynamic leg-swap walking frames. Collecting a Star grants 10s of invincibility with 3-color palette cycling and glowing sparkle particles.
  - **Ceiling Clearance Check on Powerup:** When growing from Mushroom, it checks ceiling block collisions before expanding Mario's hitbox to prevent clipping into overhead blocks!
  - **Arcade Polish:** Physical checkpoint flags that light up upon crossing, interactive toast notifications, local storage high score persistence (`localStorage.getItem('little-super-best')`), and flagpole descent into a detailed castle with arched doorways.
  - **Bug Count: 0.** Zero syntax errors, zero frame-0 crashes, zero audio glitches.
  - **Rating: 9.4 / 10.** The highest overall score on MarioBench to date. Combines deep multi-level scope with flawless zero-bug execution.



