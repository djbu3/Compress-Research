"""Apply one preselected checkpoint to a trace. No grades or references required."""

import argparse
import json
import os
from pathlib import Path

from safetensors.torch import load_file

from .io_utils import records, sha, write_jsonl
from .panel import observations
from .tracker import ARMS, Tracker, features
from .train import predict


def apply(inputs, traces, trained, arm, seed, out, test_only=False):
    cfg = json.loads((trained / "protocol.json").read_text())
    report = json.loads((trained / "results.json").read_text())
    check = trained / f"{arm}-{seed}.safetensors"
    (run,) = [r for r in report["arms"][arm]["runs"] if r["seed"] == seed]
    if sha(check) != run["checkpoint"] or any(
        sha(Path(__file__).with_name(k)) != v for k, v in cfg["code"].items()
    ):
        raise ValueError("Checkpoint or probe code mismatch")
    meta, samples = observations(inputs, traces, cfg["layer"])
    if (
        meta["model"] != cfg["model"]
        or meta["code"] != cfg["collector"]
        or meta["mode"] != cfg["training_mode"]
    ):
        raise ValueError("Wrong model, collector or decoding task")
    if any(p["status"] != "ok" for s in samples for p in s["pred"]):
        raise ValueError("Incomplete answers, run an audit first")
    if test_only:
        samples = [s for s in samples if s["split"] == "test"]
    if not samples or any(s["group"] in cfg["fit_groups"] for s in samples):
        raise ValueError("Expected groups disjoint from fitting and tuning")
    for s in samples:
        s["f"] = features(arm, s["x"])
    net = Tracker(arm, samples[0]["f"].size(-1), cfg["width"])
    net.load_state_dict(load_file(str(check)))
    forecasts = predict(net.eval(), samples, "cpu", cfg["has_transitions"], cfg["has_update"])
    inputs_by_id = {r["id"]: r for r in records(inputs)}
    rows = []
    for s, f in zip(samples, forecasts, strict=True):
        f["selected"] = s["pred"][f["chosen_prefix"]]
        if "choice" in f["selected"]:
            q = inputs_by_id[s["id"]]
            f["selected_text"] = q["choices"][f["selected"]["choice"]]
        else:
            f["selected_text"] = f["selected"]["text"]
        rows.append(f)
    if out.exists():
        raise FileExistsError("Preserve the previous application output")
    write_jsonl(out, rows)
    return len(rows)


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("inputs", "traces", "trained", "out"):
        p.add_argument("--" + key, required=True, type=Path)
    p.add_argument("--arm", default="hybrid_gru", choices=ARMS)
    p.add_argument("--seed", type=int, default=17)
    p.add_argument("--test-only", action="store_true")
    print("Scored histories", apply(**vars(p.parse_args())))


if __name__ == "__main__":
    main()
