#!/usr/bin/env bash
# Colab job: build llama.cpp for the burst-lane GPUs and leave llama-bin.tgz in /content/out.
# Runs on an L4 (12 vCPU, ~2.3 CU/h) so the G4/A100 never bills for compiling. No host-tuned CPU code.
# CUDA archs 89 (L4, 4070) and 120 (G4); add 80 for an A100. Shared libraries, so the GPU code is stored once. Local builds use CUDA 13.5, too new for the VM driver.
#   bash build-llama.sh <commit>
set -euo pipefail
commit="${1:?commit}"
cd /content; nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; nvcc --version | tail -1; nproc
git init -q llama.cpp; cd llama.cpp
git fetch -q --depth 1 https://github.com/ggml-org/llama.cpp "$commit"; git checkout -q FETCH_HEAD
command -v ninja >/dev/null || pip -q install ninja
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DCMAKE_BUILD_RPATH_USE_ORIGIN=ON -DGGML_NATIVE=OFF \
  -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES="${CUDA_ARCHS:-89;120}" > /content/out/cmake.log 2>&1 || { tail -30 /content/out/cmake.log; exit 1; }
cmake --build build -j "$(nproc)" --target llama-perplexity llama-server > /content/out/build.log 2>&1 || { tail -40 /content/out/build.log; exit 1; }
mkdir /content/pkg; cp -a build/bin/llama-perplexity build/bin/llama-server build/bin/*.so* /content/pkg/
cd /content/pkg; strip --strip-unneeded llama-* *.so* 2>/dev/null || true; echo "$commit" > COMMIT
mv /content/llama.cpp /content/llama.cpp.built                  # prove the package does not need the build tree
if ldd llama-server llama-perplexity | grep "not found"; then exit 1; fi
./llama-server --list-devices
tar -czf /content/out/llama-bin.tgz ./*; ls -la /content/out
