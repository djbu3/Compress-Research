set -euo pipefail
sed 's/limit = 32768/limit = 8192/; s/kv_cache_memory_bytes=6/kv_cache_memory_bytes=2/; s/gpu_memory_utilization=0.3/gpu_memory_utilization=0.20/; s/max_num_seqs=32/max_num_seqs=16/' worker.py > judge_worker.py
sed 's|$PWD/worker.py:|$PWD/judge_worker.py:|' start.sh > judge_start.sh
