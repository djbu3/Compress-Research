#!/usr/bin/env bash
# From an extracted copy. Expects the original frozen inputs, judgments, writer outputs and neural caches.
set -euo pipefail
cd "$(dirname "$0")"
chmod +x run
export BASE="$PWD/frozen"
sha256sum -c --quiet assets/writer-lock.sha256
sha256sum -c --quiet assets/comparison-lock.sha256
./run tests/test_core.py
if [[ "${1:-}" == all ]]; then
  ./run src/packet.py check 41,26,30,42,43,44,47,48,49,50
  ./run src/compare.py pilot pilot main
  ./run src/compare.py pilot pilot extra
  ./run src/compare.py dev dev main
  ./run src/compare.py dev dev caps
  ./run src/matched.py dev dev
  ./run src/rawrag.py dev dev
  ./run src/compare.py test test known 'raw|B1_F|JG_F|B1_B|JG_B|B1p_B'
  ./run src/compare.py test test generated 'event_all|atom_all'
  ./run src/merge.py
  ./run src/compare.py test test caps
  ./run src/matched.py test test
  ./run src/rawrag.py test test
  ./run src/limited_score.py
  for h in 42 43 44 47 48 49 50; do
    for t in json npz; do
      if ! test -e "emb/ext_test/$h/e5.$t"; then cp "emb/test/$h/e5.$t" "emb/ext_test/$h/e5.$t"; fi
    done
  done
  for cohort in dev test; do
    ./run src/history.py "$cohort" '(event|atom|raw)_(all|(density|diverse|detail|fifo|old|random)(1000|1500|3000|6000))'
  done
fi
./run src/second.py check
./run src/optional.py verify
./run src/sanity.py verify
./run src/report.py
./run src/export.py
./run src/mechanism.py
./run src/half.py
./run src/document.py
./run research/scaling.py
./run tests/validate.py
