set -eu
bash prepare_guard.sh
sed 's/gpu_memory_utilization=0.3/gpu_memory_utilization=0.14/' guard_worker.py > reader_worker.py
sed 's|$PWD/guard_worker.py:|$PWD/reader_worker.py:|' guard_start.sh > reader_start.sh
