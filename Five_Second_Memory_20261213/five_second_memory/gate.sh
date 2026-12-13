#!/bin/bash
set -eu
./trial world-final world_test.py
./trial gate3 tests/gate.py
for reg in plain paraphrase; do
 for scope in classical store; do ./trial valid-$scope-$reg baselines.py gate $scope $reg; done
done
for stage in tiny gate; do
 for fam in bm25,ppr mmr,neighbor prf,static; do ./trial calibrate-$stage-$fam calibrate.py $stage $fam; done
done
./trial tuned calibrate.py select
cmp data/calibration.json scores/retired/v2/calibration.json
