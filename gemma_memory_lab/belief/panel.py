"""Checksummed observations and separate supervision for the offline research probes."""

import json
from collections import Counter

import torch

from .collect import load_case
from .io_utils import digest, inputs, records, sha

# Original v0.3 development conversations, subdivided for fitting/tuning.
# Prior inspection means all LoCoMo comparisons remain retrospective.
SPLIT = {
    **{f"conv-{n}": "train" for n in (41, 43, 47)},
    "conv-49": "dev",
    **{f"conv-{n}": "test" for n in (26, 30, 42, 44, 48, 50)},
}


def partition(group):
    if group in SPLIT:
        return SPLIT[group]
    if group.startswith(("train-", "dev-", "test-")):
        return group.split("-")[0]
    raise ValueError("Unknown source group, supply a frozen split in panel.py")


def observations(path, traces, layer):
    rows = inputs(path)
    meta = json.loads((traces / "manifest.json").read_text())
    complete = json.loads((traces / "complete.json").read_text())
    if (
        meta["inputs"] != sha(path)
        or meta["rows"] != len(rows)
        or complete["manifest"] != digest(meta)
        or complete["predictions"] != sha(traces / "predictions.jsonl")
        or set(complete["rows"]) != {r["id"] for r in rows}
    ):
        raise ValueError("Incomplete or mismatched collection")
    li = meta["layers"].index(layer)
    answers = records(traces / "predictions.jsonl")
    samples = []
    seen = {}
    for i, (row, resp) in enumerate(zip(rows, answers, strict=True)):
        uid, group = row["id"], row["group"]
        info, arrays = load_case(traces / f"{i:07d}.npz", row, complete["rows"][uid])
        if info["predictions"] != resp["predictions"] or uid != resp["id"]:
            raise ValueError("Misaligned prediction")
        # Require an exact full-prompt duplicate to stay in the same split.
        signature = digest([row[k] for k in ("question", "initial", "memories", "choices")])
        if seen.setdefault(signature, partition(group)) != partition(group):
            raise ValueError("Full prompt reused across splits")
        x = {
            k: torch.from_numpy(v[:, li] if k.endswith("_h") else v).float()
            for k, v in arrays.items()
        }
        samples.append(
            dict(
                id=uid,
                group=group,
                split=partition(group),
                x=x,
                pred=info["predictions"],
                choices=len(row["choices"]),
            )
        )
    return meta, samples


def supervision(data, traces, samples, grades=None):
    """Pair scores at time t use ONE reference at t, including on genuine updates."""
    choice = bool(samples[0]["choices"])
    if choice == (grades is not None):
        raise ValueError("Only free text requires a grades file")
    if not choice:
        info = json.loads((grades.parent / "manifest.json").read_text())
        if info["targets"] != sha(data / "targets.jsonl") or info["trace_sha"] != sha(
            traces / "complete.json"
        ):
            raise ValueError("Wrong grade references or traces")
    target = {r["id"]: r for r in records(data / "targets.jsonl" if choice else grades)}
    if set(target) != {s["id"] for s in samples}:
        raise ValueError("Expected exactly one label sequence per ID")
    signature = sha(traces / "complete.json")
    statuses = Counter()
    for s in samples:
        r = target[s["id"]]
        pred = s["pred"]
        if choice:
            gold = r["labels"]
            if (
                len(gold) != len(pred)
                or gold[-1] is None
                or any(
                    g is not None and (type(g) is not int or not 0 <= g < s["choices"])
                    for g in gold
                )
            ):
                raise ValueError("Bad prefix labels")
            y = [
                -1 if g is None else int(p["choice"] == g) for p, g in zip(pred, gold, strict=True)
            ]
            # Mark unknown prefix outcomes as -1. A pair with only a reviewed final
            # label does not provide transition supervision.
            before = [-1] + [
                -1 if g is None or prev is None else int(p["choice"] == g)
                for p, g, prev in zip(pred[:-1], gold[1:], gold[:-1], strict=True)
            ]
            statuses.update("unlabeled" if g is None else "ok" for g in gold)
        else:
            y = r["correct"]
            if (
                r["trace_sha"] != signature
                or len(y) != len(pred)
                or len(r["status"]) != len(pred)
                or any(type(v) is not int or v not in (0, 1) for v in y)
            ):
                raise ValueError("Mismatched grades")
            statuses.update(r["status"])
            if any(
                (p["status"] != "ok" and status != p["status"]) or (status != "ok" and v)
                for p, status, v in zip(pred, r["status"], y, strict=True)
            ):
                raise ValueError("Failed response graded as correct")
            before = [-1] + y[:-1]
        # Whether the evidence warrants changing the reference is separate
        # from whether the reader happens to change its answer.
        update = [-1] * len(pred)
        if choice:
            for t in range(1, len(gold)):
                if gold[t - 1] is not None and gold[t] is not None:
                    update[t] = int(gold[t] != gold[t - 1])
        s["update"] = torch.tensor(update)
        s["y"] = torch.tensor(y)
        s["joint"] = torch.tensor(
            [2 * a + b if min(a, b) >= 0 else -1 for a, b in zip(before, y, strict=True)]
        )
    return dict(statuses)
