#!/bin/bash
# Rebuild in a fresh directory, using the sealed model outputs, rerank scores and private evidence reviews.
set -euo pipefail
cd "$(dirname "$0")"
export ORIGIN="$PWD/prior/inputs" LIFELONG_MATH="$PWD/prior"
sha256sum --quiet -c research/prior.sha256
(cd graph && sha256sum --quiet -c FIXED.sha256)
target="${1:-$(mktemp -d /tmp/omission-XXXXXX)}"
mkdir -p "$target"; target="$(realpath "$target")"
if [[ -n "$(ls -A "$target")" ]]; then echo "Choose an empty replay directory" >&2; exit 1; fi
export EXPECT="$PWD"
cp -r src run measure tests design graph diagnostics audit "$target/"
ln -s "$PWD/gpu" "$target/gpu"
cd "$target"
./run src/prepare.py
./run src/learn.py adaptive
cmp "$EXPECT/design/error.json" design/error.json
python3 -B graph/seed.py --adaptive design/error.json
cmp "$EXPECT/graph/adaptive.json" graph/adaptive.json
python3 -B graph/check.py >graph/checks.json
./run src/learn.py all
./run src/proposals.py
./run src/fact_risk.py
./run src/preserve.py all 26,30,42,43,44,47,48,49,50
./run src/raw_codec.py
test "$(find gpu/ce_jobs/all -name "*.gz" | wc -l)" -eq 7
./run src/evaluate.py project all test
./run src/evaluate.py dense all 26,30,42,43,44,47,48,49,50
./run src/evaluate.py pair all test
./run src/random_control.py
./run src/report.py dense all
./run src/report.py pair all
bash diagnostics/run.sh
bash diagnostics/targets.sh
for key in early late primary atomrepair repaira repairb repairc; do cp "$EXPECT/audit/$key.labels" "$EXPECT/audit/$key.txt" audit/; done
./run src/spot.py early late atomrepair primary
./run src/recheck.py
./run src/metrics.py all
./run src/audit_cost.py
./run src/analysis.py
./run src/displacement.py
./run tests/check.py
./run tests/final.py
for f in tables/{pair_queries,dense_queries,life,verifier_audit,proposals,fact_risk,synth,predict,work,audit,direct,jaccard}.csv; do cmp "$f" "$EXPECT/$f"; done
echo "Independent cache replay passed in $target"
