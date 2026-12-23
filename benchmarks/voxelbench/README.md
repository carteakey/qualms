# 🏰 VoxelBench

> **One-shot 3D world-synthesis bench for LLMs** — detailed, fully rendered environments built from code.

VoxelBench asks models to generate a **complete, renderable 3D environment** from a single prompt. Unlike CRTBench (games, no external libraries allowed), VoxelBench embraces real rendering stacks: Three.js scenes, lighting, instancing, and animation. The question is not "does it run?" but **"how close to a polished, detailed environment did one shot get?"**

## The prompt

> Create a fully rendered, highly detailed medieval castle environment using Three.js, built entirely from voxel-style geometry.

[`voxel_castle.txt`](../../tasks/build/voxel_castle.txt)

## What a good run looks like (reference bar)

The curated reference implementation ([`reference/`](reference/), preview below) sets the bar. It contains:

- A floating-island terrain with noise-generated hills and strata
- A moat with translucent water and a drawbridge
- Curtain walls with crenellations, 4 corner towers with conical roofs and animated flags
- A gatehouse with portcullis and flanking turrets
- A central keep with banded stonework, windows, corner turrets, and a pyramid roof
- Courtyard buildings: chapel, barracks, well, market stalls, banners
- ~60k voxels batched into `InstancedMesh` groups (one draw call per palette color)
- Golden-hour sun with soft shadows, fog, flickering torch point lights
- Per-voxel color jitter, orbit controls, auto-orbit

Preview (headless SwiftShader render, 1024×640):

![Reference render](previews/reference.png)

## Scoring rubric (editorial)

| Axis | What to look for |
|---|---|
| **Renders clean** | No console errors, scene visible, no blank canvas |
| **Detail** | Structural richness: walls, towers, gate, interior buildings, decoration |
| **Technique** | Instancing, materials, lighting, shadows, fog — not a wall of flat cubes |
| **Composition** | Terrain, pathing, scale, camera framing, palette cohesion |
| **Motion** | Animation: flags, flicker, orbit, water |

## Running a model against it

1. Give the model the prompt in [`tasks/build/voxel_castle.txt`](../../tasks/build/voxel_castle.txt) with a one-shot code-generation harness.
2. Save its output as a static site under `runs/<model>/` (multi-file is fine — vendor `three` locally; `file://` origins block ES modules, so it must be served over HTTP).
3. Smoke-test with [`scripts/smoke_test.sh`](scripts/smoke_test.sh):

```bash
benchmarks/voxelbench/scripts/smoke_test.sh benchmarks/voxelbench/runs/some_model/
# → serves the dir, headless-renders it, reports console errors + pixel diversity
```

4. Open it in a real browser and score against the rubric above. Record results in `runs/<model>/NOTES.md`.

## Serving remotely

```bash
python3 -m http.server 8899 --bind 0.0.0.0 --directory benchmarks/voxelbench
# http://<tailscale-ip>:8899/
```