#!/bin/bash
set -eu
./run_local.sh run_eval.py >> evaluation.log 2>&1
./run_local.sh validate.py eval > eval_validation.log
./run_local.sh summarize.py eval > eval_summary.log
python3 blind.py make eval eval
./run_local.sh endpoint_qa.py > endpoint.log 2>&1
./run_local.sh qa_summary.py eval --split eval > endpoint_summary.log
./run_local.sh qa_budget.py
./run_local.sh checks.py eval > eval_checks.log
