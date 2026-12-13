#!/bin/bash
# Verify the actual archived numbers without internet or generation.
set -euo pipefail
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS
./run prepare.py
./run grading.py
./run scoring.py
./run mask.py
./run analysis/language.py
./run second.py
./run replay_score.py
./run mask2.py
./run reliability9.py
./run stream.py dev2
./run stream.py eval
./run analysis/stream_audit.py
./run saturation.py
./run transfer.py
./run statistics9.py
./run checks/test_stream.py
./run checks/verify.py
./run analysis/explorer.py
python3 -B analysis/render.py
(cd analysis/witness && python3 -B -m unittest -v test_witness)
(cd lit && python3 -B check_gap.py | diff -u gap_checks.txt -)
sha256sum --quiet -c SHA256SUMS
echo 'Portable replay passed'
