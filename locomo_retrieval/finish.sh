#!/bin/bash
# Summarize the ten completed verifier shards and validate the release.
set -euo pipefail
cd "$(dirname "$0")"
all=(conv-26 conv-30 conv-41 conv-42 conv-43 conv-44 conv-47 conv-48 conv-49 conv-50)
bash env.sh metrics.py auto "${all[@]}" > summary_auto.log
bash env.sh lifecycle.py
bash env.sh compare.py auto agreement > agreement.log
bash env.sh adjacent.py both > adjacent.log
bash env.sh subsets.py summary > subset.log
bash env.sh offline_cost.py > offline.log
bash env.sh causal_compare.py both > causal.log
bash env.sh export_cases.py auto > export.log
bash env.sh verify.py > verification.log
cat verification.log
bash env.sh report.py
python3 render.py
