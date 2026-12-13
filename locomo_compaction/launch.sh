set -eu
cd ~/locomo_1213
docker run -d --rm --name locomo-1213 --gpus all --shm-size=4g -p 127.0.0.1:18723:8000 -v "$PWD/model:/model:ro" -e HF_HUB_OFFLINE=1 -e VLLM_USE_DEEP_GEMM=0 -e VLLM_DISABLED_KERNELS=DeepGemmFp8BlockScaledMMKernel -e VLLM_NO_USAGE_STATS=1 -e DO_NOT_TRACK=1 vllm/vllm-openai:qwen38 /model --served-model-name local --max-model-len 32768 --max-num-seqs 48 --max-num-batched-tokens 4096 --kv-cache-memory-bytes 16106127360 --gpu-memory-utilization 0.28 --enable-prefix-caching --generation-config vllm --disable-uvicorn-access-log
