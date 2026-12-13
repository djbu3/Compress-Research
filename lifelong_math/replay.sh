#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export DISCOVERY="${DISCOVERY:-$PWD/inputs}"
case "${1:-check}" in
check)
  if test -s MANIFEST.sha256; then sha256sum -c --quiet MANIFEST.sha256; fi
  sha256sum -c --quiet provenance/inputs.sha256
  for t in dp check_prefix boolean_test artifacts; do ./run "tests/$t.py"; done
  ;;
cached)
  ./replay.sh check
  for arg in "tests/area.py" "src/prior.py" "src/replay.py pilot" "src/replay.py dev" "src/replay.py hold" "src/replay.py thin" "src/projection.py compare" "src/history.py" "src/boolean.py" "src/order.py" "src/recheck.py check test" "src/capce.py eval" "src/damage.py" "src/summary.py ce" "src/wire.py"; do
    read -ra cmd <<< "$arg"
    echo ./run "$arg"
    ./run "${cmd[@]}"
  done
  sha256sum -c --quiet design/regression.sha256
  ;;
extended)
  ./replay.sh cached
  for part in pilot dev test; do ./run src/lineage.py "$part"; done
  for part in dev test; do ./run src/geometry.py "$part" keys; done
  ./run src/realpgf.py
  ./run src/slots.py
  ./run src/projection.py curve
  ./run src/projection.py compare
  ;;
*) echo 'choose check, cached or extended';exit 2;;
esac
