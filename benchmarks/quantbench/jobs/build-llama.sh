#!/usr/bin/env bash
# Colab job: build llama.cpp for the burst-lane GPUs and leave llama-bin.tgz in /content/out.
# Runs on a high-RAM CPU machine (8 vCPU, no GPU), so no GPU bills for compiling. No host-tuned CPU code.
# CUDA_ARCHS: 75 T4, 80 A100, 89 L4 and 4070, 120 G4. Shared libraries, so the GPU code is stored once. Local builds use CUDA 13.5, too new for the VM driver.
#   bash build-llama.sh <commit>
set -euo pipefail
commit="${1:?commit}"
cd /content; nproc
export PATH="/usr/local/cuda/bin:$PATH"
if ! command -v nvcc >/dev/null; then                           # CPU machines have no CUDA: install what the GPU machines have
  . /etc/os-release; repo="https://developer.download.nvidia.com/compute/cuda/repos/ubuntu${VERSION_ID//./}/x86_64"
  curl -fsSL "$repo/3bf863cc.pub" | gpg --dearmor -o /usr/share/keyrings/cuda.gpg
  echo "deb [signed-by=/usr/share/keyrings/cuda.gpg] $repo /" > /etc/apt/sources.list.d/cuda.list
  { apt-get update && apt-get install -y --no-install-recommends cuda-nvcc-13-0 cuda-cudart-dev-13-0 libcublas-dev-13-0 cuda-nvml-dev-13-0 cuda-driver-dev-13-0; } > /content/out/apt.log 2>&1 || { tail -20 /content/out/apt.log; exit 1; }
  [ -e /usr/local/cuda ] || ln -s /usr/local/cuda-13.0 /usr/local/cuda
  ln -sf "$(find /usr/local/cuda-13.0/ -path '*stubs/libcuda.so' | head -1)" /usr/local/cuda/lib64/libcuda.so.1    # the real one comes with the GPU driver
  echo /usr/local/cuda/lib64 > /etc/ld.so.conf.d/cuda-build.conf; ldconfig
fi
nvcc --version | tail -1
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
./llama-server --list-devices || true                            # lists nothing on a CPU machine
tar -czf /content/out/llama-bin.tgz ./*; ls -la /content/out
