#!/bin/bash
set -euo pipefail
cd "$HOME/writer_loss_1213/gpu"
job=$1; shift
mkdir -p labels writers2 score
exec docker run --rm --gpus all --network none --name "loss-$job-1213" --shm-size=4g --user "$(id -u):$(id -g)" -e HOME=/tmp -e VLLM_HOST_IP=127.0.0.1 -e VLLM_NO_USAGE_STATS=1 -e DO_NOT_TRACK=1 -e VLLM_USE_DEEP_GEMM=0 -e VLLM_DISABLED_KERNELS=DeepGemmFp8BlockScaledMMKernel -e HF_HUB_OFFLINE=1 -e HF_HOME=/tmp/hf -e TOKENIZERS_PARALLELISM=false -e OMP_NUM_THREADS=2 -v "$PWD:/work" -v "$HOME/locomo_1213/model:/model:ro" -v "$HOME/retrieval_1213/judge:/judge:ro" -v "$HOME/discovery_1213/ce:/work/ce:ro" -w /work --entrypoint python3 vllm/vllm-openai:qwen38 -Bu "src/$job.py" "$@"
