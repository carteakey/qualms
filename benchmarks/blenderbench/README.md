# BlenderBench

One prompt, one Python script, one render. The model writes a script that models, lights and renders a scene in headless
Blender. It is judged like VoxelBench: does it run, then how good does the render look.

- Prompt: [`prompts/lighthouse.txt`](prompts/lighthouse.txt). The script writes to `$OUT_PNG` and `$OUT_BLEND`.
- The script is untrusted model output. Run it in a sandbox with no network and no access to your home folder.
- No runs yet. The first come from [quantbench](../quantbench/README.md).
