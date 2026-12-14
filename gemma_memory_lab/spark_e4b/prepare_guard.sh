#!/usr/bin/env bash
# vLLM FINISHED_REPETITION is never a successful answer. Same greedy sampler.
set -eu
sed -e '/from vllm import LLM/a\    from vllm.sampling_params import RepetitionDetectionParams' \
    -e 's/max_tokens=None)/max_tokens=None, repetition_detection=RepetitionDetectionParams(max_pattern_size=64, min_count=8))/' \
    -e 's/g.finish_reason == "stop" and answer/g.finish_reason == "stop" and g.stop_reason != "repetition_detected" and answer/' \
    -e 's/finish=g.finish_reason, text=answer/finish=g.finish_reason, reason=g.stop_reason, text=answer/' \
    worker.py > guard_worker.py
sed 's|$PWD/worker.py:|$PWD/guard_worker.py:|' start.sh > guard_start.sh
