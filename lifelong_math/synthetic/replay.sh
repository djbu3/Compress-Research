#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c --quiet LOCK.sha256 FROZEN.sha256 GATE-LOCK.sha256 GATE-FROZEN.sha256 NATURAL-LOCK.sha256 NATURAL-FROZEN.sha256 STRESS-LOCK.sha256 STRESS-FROZEN.sha256
bash run.sh check_tests test_cases.py
bash run.sh check_pilot pool.py pilot
bash run.sh check_summary summarize.py pilot
bash run.sh check_holdout pool.py holdout
bash run.sh check_held_stats summarize.py holdout
bash run.sh check_gate gate.py test
bash run.sh check_canonical canonical.py
bash run.sh check_stress stress.py test
if [[ "${1:-}" == natural ]]; then
  bash natural.sh test
  bash run.sh check_audit audit.py
fi
