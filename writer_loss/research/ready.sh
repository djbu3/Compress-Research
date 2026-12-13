#!/bin/bash
set -euo pipefail
cohort=26,30,42,43,44,47,48,49,50
test "$(wc -l <gpu/labels/real_atom.jsonl)" -eq 7315
./measure learn_all ./run src/learn.py all
./measure atom ./run src/preserve.py atom "$cohort"
./measure ce_project ./run src/evaluate.py project all test &
project=$!
./measure dense_atom ./run src/evaluate.py dense atom "$cohort"
./measure spot_atom ./run src/spot.py atomrepair
./measure metrics ./run src/metrics.py all
./measure audit_cost ./run src/audit_cost.py
./measure summary_dense ./run src/report.py dense all
wait "$project"
