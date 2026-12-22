#!/usr/bin/env bash
# Colab job: build llama.cpp for the burst-lane GPUs and leave llama-bin.tgz in /content/out.
# Runs on an L4 (12 vCPU, ~2.3 CU/h) so the G4/A100 never bills for compiling. Static, no host-tuned CPU
# code, CUDA archs 80 (A100), 89 (L4, 4070) and 120 (G4). Local builds use CUDA 13.5, too new for the VM driver.
#   bash build-llama.sh <commit>
set -euo pipefail
commit="${1:?commit}"
cd /content; nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; nvcc --version | tail -1; nproc
git init -q llama.cpp; cd llama.cpp
git fetch -q --depth 1 https://github.com/ggml-org/llama.cpp "$commit"; git checkout -q FETCH_HEAD
command -v ninja >/dev/null || pip -q install ninja
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=OFF \
  -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES="80;89;120" > /content/out/cmake.log 2>&1 || { tail -30 /content/out/cmake.log; exit 1; }
cmake --build build -j "$(nproc)" --target llama-perplexity llama-server llama-bench > /content/out/build.log 2>&1 || { tail -40 /content/out/build.log; exit 1; }
cd build/bin; ldd llama-server | grep -i "not found" && exit 1
CUDA_VISIBLE_DEVICES=0 ./llama-bench --list-devices || true
echo "$commit" > COMMIT; tar -czf /content/out/llama-bin.tgz llama-perplexity llama-server llama-bench COMMIT
ls -la /content/out
