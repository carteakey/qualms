# BlenderBench

One prompt, one Python script, one render. The model writes a script that models, lights and renders a scene in headless
Blender. It is judged like VoxelBench: does it run, then how good does the render look.

- Prompt: [`blender_lighthouse.txt`](../../tasks/build/blender_lighthouse.txt). The script writes to `$OUT_PNG` and `$OUT_BLEND`.
- The script is untrusted model output. Run it in a sandbox with no network and no access to your home folder.
- [`render.py`](../quantbench/render.py) does that with bwrap: no network, no home folder, a 10 GB memory limit and a 20 minute
  time limit. A script that fails keeps its error and is not repaired.
- No runs yet. The first come from [quantbench](../quantbench/README.md).
