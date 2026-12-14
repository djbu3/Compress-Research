#!/usr/bin/env bash
set -euo pipefail
umask 077
role=${1:?g, r or j}
model=/model
case "$role" in
  g)
    root="$PWD/model"
    test -s receipt.json
    identity="google/gemma-4-E4B-it@4ecc2ba63bcac23ba4a767fc87025b1450f84c9c"
    ;;
  r)
    root="${READER_MODEL:?Set READER_MODEL to the pinned local reader directory}"
    identity="Qwen/Qwen3-4B-Instruct-2507-FP8@8591804019c8b22094c3b5b4454e0edc05dffc98"
    ;;
  j)
    root="$HOME/.cache/huggingface/hub"
    model=/model/models--nvidia--Qwen3.8-27B-NVFP4/snapshots/482ca0f3832238542f8f5295dde86b5f22711d80
    identity="nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80"
    ;;
  *) exit 2;;
esac
mkdir -p "$role"
test ! -f "$role/STOP"
image=sha256:2a6de0b03f973f931bcc072e517d94ae6048545a317d8b93ddd75ccaa9144a07
exec docker run --rm --gpus all --network none --user "$(id -u):$(id -g)" \
  --name "e4-study1411-$role" --shm-size=4g -e HOME=/tmp -e HF_HOME=/tmp/hf \
  -e HF_HUB_OFFLINE=1 -e VLLM_HOST_IP=127.0.0.1 -e VLLM_NO_USAGE_STATS=1 \
  -e VLLM_USE_DEEP_GEMM=0 -e VLLM_DISABLED_KERNELS=DeepGemmFp8BlockScaledMMKernel \
  -e TOKENIZERS_PARALLELISM=false -e OMP_NUM_THREADS=2 -e DO_NOT_TRACK=1 \
  -e MODEL="$model" -e IDENTITY="$identity" -v "$root:/model:ro" \
  -v "$PWD/$role:/work/$role" -v "$PWD/worker.py:/work/worker.py:ro" \
  -w /work --entrypoint python3 "$image" -Bu worker.py "$role"
