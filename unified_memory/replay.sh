#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS
./run setup10.py
./run packets.py
./run gold.py
./run checks/packets_again.py
./run build.py cached
./run masking.py
./run context_audit.py
./run checks/misses.py
./run analysis/acquisition.py
./run analysis/retrieval/screen.py
./run analysis/retrieval/votes.py
./run analysis/retrieval/intervene.py
./run supplement.py
./run checks/deploy.py
./run checks/structural.py
./run checks/preflight.py
./run measure.py large small
./run behavior.py large small
./run interventions.py
./run readback.py
./run tables.py
./run checks/path_audit.py
./run analysis/sensitivity.py large small audit
./run checks/numeric.py
./run analysis/figures.py
python3 -B analysis/render.py
./run checks/report.py
echo 'Cached study replay passed'
