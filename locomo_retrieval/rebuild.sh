#!/bin/bash
# Run in a working copy. All commands read the saved search rankings and judgments.
set -euo pipefail
cd "$(dirname "$0")"
main=(conv-42 conv-43 conv-44 conv-47 conv-48 conv-49 conv-50)
all=(conv-26 conv-30 conv-41 "${main[@]}")
sha256sum -c --quiet decision_lock.sha256
sha256sum -c --quiet mid/lock.sha256
sha256sum -c --quiet subsets/lock.sha256
bash env.sh test_semantics.py
bash env.sh evaluate.py sample "${main[@]}"
for mode in review auto; do
  bash env.sh evaluate.py "$mode" "${all[@]}"
  bash env.sh metrics.py "$mode" "${all[@]}"
done
bash env.sh costing.py
bash env.sh compare.py review auto agreement
bash env.sh diagnosis.py
bash env.sh sensitivity.py
bash env.sh provenance.py
bash env.sh lifecycle.py
bash env.sh adjacent.py both
bash env.sh subsets.py summary
bash env.sh offline_cost.py
bash env.sh causal_compare.py both
bash env.sh export_cases.py review auto
bash env.sh verify.py
bash env.sh casepack.py
bash env.sh report.py
"${REPORT_PYTHON:-python3}" render.py
