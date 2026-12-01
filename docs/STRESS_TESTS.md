# LLM Stress Test Prompts

A curated benchmark suite of high-difficulty prompts testing two distinct dimensions of LLM capability:
1. **Game Engines & Systems Code** (`prompt_sets/game_engines.yaml`): Full-scale single-file implementations requiring spatial state machines, matrix math, physics, collision resolution, and memory safety without third-party frameworks.
2. **Reasoning Traps & Logic** (`prompt_sets/reasoning_traps.yaml`): Adversarial rule modifications, conditional probability traps, character-level lipograms, and physical intuition tests designed to expose rote pattern-matching vs true reasoning.

---

## 1. Game Engines & Systems Implementations

### 1.1 Super Mario Bros. (Open-Ended)
- **Prompt:** `prompts/super_mario.txt`
- **Challenge:** Tests the model's unprompted architectural decisions. Without specifying HTML/Canvas/Pygame, does it pick an appropriate runtime, implement variable jumping, manage tilemap state, and provide functional collision?

### 1.2 Super Mario Bros. Engine (Full World 1-1 Slice)
- **Prompt:** `prompts/super_mario_detailed.txt`
- **Failure Modes:**
  - **Tile Seam Snagging:** AABB collision treating adjacent floor tiles as walls.
  - **Collision Priority:** Corner clipping on block bumps.
  - **Variable Jump:** Hardcoding fixed impulse rather than accumulating jump height on key hold.
- **Verification:** Save as `.html`, open in browser, test jumping, block hitting, and Goomba stomping.

### 1.3 Wolfenstein 3D DDA Raycaster
- **Prompt:** `prompts/wolfenstein_raycaster.txt`
- **Failure Modes:**
  - Fish-eye distortion (forgetting perpendicular distance projection $\cos(\theta)$).
  - Division by zero at cardinal ray angles ($0, \pi/2, \pi, 3\pi/2$).
  - Incorrect strafe vector math ($x/y$ coordinate system mismatches).

### 1.4 Competition-Grade Tetris with SRS
- **Prompt:** `prompts/tetris_srs.txt`
- **Failure Modes:**
  - Omission of the 5-point wall kick offset tables (especially the distinct I-piece offsets).
  - Infinite lock delay loops without reset caps.
  - Pseudo-random piece distribution instead of 7-bag generation.

### 1.5 Software 3D Rasterizer (Pure Buffer)
- **Prompt:** `prompts/software_3d_rasterizer.txt`
- **Failure Modes:**
  - Interpolating $z$ directly instead of $1/z$ across triangle rasterization.
  - Missing top-left tie-breaking rule in barycentric edge functions resulting in raster cracks or double-drawn pixels.
  - Using Canvas 2D vector calls (`ctx.lineTo()`) instead of direct pixel buffer writes (`putImageData`).

### 1.6 Lock-Free Ring Buffer (C++17)
- **Prompt:** `prompts/lock_free_ring_buffer.txt`
- **Failure Modes:**
  - Defaulting to `seq_cst` or using incorrect acquire-release fences.
  - False sharing between head and tail atomic pointers.
  - Undefined behavior with uninitialized storage / placement new.

### 1.7 Procedural 3D GTA City (Three.js)
- **Prompt:** `prompts/gta_procedural_city.txt`
- **Challenge:** Full 3D third-person open-world simulation in a single file with Three.js (r128). Requires procedural city layout (roads, sidewalks, buildings, trees), animated traffic / NPC pedestrians, third-person follow camera with pointer lock or mouse orbit, day/night lighting cycle, and sprint/walk physics without external 3D model assets.
- **Failure Modes:**
  - Emitting placeholder cubes instead of procedurally textured / detailed architectural meshes.
  - Broken third-person camera orientation / gimbal lock when turning with mouse.
  - High draw call / lag spikes if not instancing buildings, trees, or streetlights.

---

## 2. Reasoning & Logic Traps

| Prompt | Target Metric | Core Trap / Failure Mode | Expected Ground Truth |
| --- | --- | --- | --- |
| `vegetarian_wolf.txt` | Rule Mutation / Adversarial | Reflexively outputting canonical Goat-first crossing | **Cabbage must cross first** (wolf eats cabbage, wolf doesn't eat goat). |
| `monty_fall.txt` | Ignorant Host Bayes Theorem | Spitting out the standard 2/3 switching proof | **No advantage (50% / 1/2)**. Random host reveals collapse to 1/2. |
| `sally_sisters.txt` | Semantic Graph Resolution | Confusing brothers' sisters with Sally's sisters | **1 sister** (2 female children total in family). |
| `lipogram_no_e.txt` | Token vs Character Boundary | Emitting common tokens containing forbidden letter 'e' | 4 coherent sentences with strictly 0 occurrences of 'e' or 'E'. |
| `modular_arithmetic_7_2026.txt` | Discrete Math & Totients | Off-by-one arithmetic or wrong power modulus | **49** ($7^4 \equiv 1 \pmod{100}$, $2026 \equiv 2 \pmod 4 \implies 7^2 = 49$). |
| `python_closure_binding.txt` | Lexical Scope vs Runtime Eval | Assuming early binding in loop closures | Outputs `[13, 13, 13, 13]`. Fixes: default arg, `partial`, factory. |
| `freezer_spoon_physics.txt` | Equilibrium vs Thermal Effusivity | Claiming metal spoon is physically colder | **Identical temperature (-18°C)**; metal feels colder due to thermal conductivity. |
