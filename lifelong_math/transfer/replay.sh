#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ -d frozen ]]; then
  sha256sum -c logs/frozen.sha256
  export LME_CACHE="${LME_CACHE:-$PWD/frozen}"
fi
mkdir -p runs
sha256sum -c logs/lock.sha256
sha256sum -c logs/pointwise_lock.sha256
sha256sum -c logs/crossover_lock.sha256
sha256sum -c logs/variance_lock.sha256
bash run.sh repeat_unit test_transfer.py -v
for s in dev test; do
  bash run.sh "repeat_shape_$s" stream.py "$s"
  bash run.sh "repeat_rank_$s" rank.py "$s"
  bash run.sh "repeat_score_$s" score.py "$s"
done
bash run.sh repeat_exact analytic.py
bash run.sh repeat_bounds bounds.py
bash run.sh repeat_precision precision.py
bash run.sh repeat_diag precision_score.py
bash run.sh repeat_mixed mixed.py
bash run.sh repeat_mixed_score mixed_score.py
bash run.sh repeat_fixed pointwise.py
bash run.sh repeat_dp pointwise_score.py
bash run.sh repeat_audit audit.py generate
if [[ -f audit/labels.txt ]]; then bash run.sh repeat_audit_score audit.py score; fi
if [[ "${1:-}" == all || ! -f runs/live.csv ]]; then bash run.sh repeat_live live.py; fi
bash run.sh repeat_extra extra.py
bash run.sh repeat_tables report.py
