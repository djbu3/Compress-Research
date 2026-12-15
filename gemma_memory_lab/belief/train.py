"""Fit frozen-feature probes on disjoint groups and replay a last-block decision."""

import argparse
import json
import os
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from statistics import median

import numpy as np
import torch
from safetensors.torch import save_file
from torch.nn.utils.rnn import pad_sequence

from .io_utils import bind, sha, write_json, write_jsonl
from .panel import observations, supervision
from .tracker import ARMS, Tracker, features, loss

ORDER = ["wrong_wrong", "repair", "damage", "right_right"]


def batch(samples, device, supervised=True):
    x = pad_sequence([s["f"] for s in samples], batch_first=True).to(device)
    if not supervised:
        return x
    return (
        x,
        *(
            pad_sequence([s[k] for s in samples], batch_first=True, padding_value=-1).to(device)
            for k in ("y", "joint", "update")
        ),
    )


def fit(arm, train, dev, args, seed):
    """Uses no test samples. Early stopping is based on dev loss only."""
    torch.manual_seed(seed)
    net = Tracker(arm, train[0]["f"].size(-1), args.hidden).to(args.device)
    opt = torch.optim.AdamW(net.parameters(), lr=args.lr)
    rand = np.random.default_rng(seed)
    validation = batch(dev, args.device)
    best = None
    for epoch in range(args.epochs):
        net.train()
        indices = rand.permutation(len(train))
        for i in range(0, len(indices), args.batch):
            data = [train[j] for j in indices[i : i + args.batch]]
            x, y, joint, update = batch(data, args.device)
            cost = loss(net(x), y, joint, update)
            opt.zero_grad(set_to_none=True)
            cost.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0, error_if_nonfinite=True)
            opt.step()
        net.eval()
        with torch.no_grad():
            x, y, joint, update = validation
            value = float(loss(net(x), y, joint, update))
        if not np.isfinite(value):
            raise ValueError("Nonfinite validation loss")
        if best is None or value < best[0]:
            best = value, epoch + 1, deepcopy(net.state_dict())
    net.load_state_dict(best[2])
    return net.eval(), best[1]


@torch.inference_mode()
def predict(net, samples, device, has_transitions=True, has_update=True):
    """Return one score per prefix. This function never accesses a label."""
    out = net(batch(samples, device, supervised=False)).cpu()
    probs = out[..., 0].sigmoid()
    joint = out[..., 1:5].softmax(-1)
    if not torch.isfinite(out).all():
        raise ValueError("Nonfinite predictions")
    for idx, s in enumerate(samples):
        n = len(s["f"])
        changes = joint[idx, 1:n].tolist() if has_transitions else []
        # Joint, not conditional, probabilities. A tie preserves the full evidence.
        use_previous = bool(changes and changes[-1][2] > changes[-1][1])
        yield dict(
            id=s["id"],
            p_correct=probs[idx, :n].tolist(),
            transitions=changes,
            p_update=out[idx, 1:n, 5].sigmoid().tolist() if has_update else [],
            chosen_prefix=n - 1 - int(use_previous),
        )


def score(samples, forecasts=None):
    """Score full-evidence answers first. Compare against the SAME final reference."""
    native = [int(s["y"][-1]) for s in samples]
    result = dict(
        n=len(samples),
        groups=len({s["group"] for s in samples}),
        native_correct=sum(native),
        native_accuracy=float(np.mean(native)),
    )
    pairs = Counter(int(v) for s in samples for v in s["joint"] if v >= 0)
    result["all_transitions"] = dict(zip(ORDER, [pairs[i] for i in range(4)], strict=True))
    last = [int(s["joint"][-1]) for s in samples]
    eligible = all(v >= 0 for v in last)
    if eligible:
        result["previous_correct"] = sum(v // 2 for v in last)
        result["last_transitions"] = dict(
            zip(ORDER, [last.count(i) for i in range(4)], strict=True)
        )
        full_groups = defaultdict(list)
        for sample, value in zip(samples, native, strict=True):
            full_groups[sample["group"]].append(value)
        result["native_all_correct_groups"] = sum(map(all, full_groups.values()))
        result["last_block_oracle_correct"] = sum(v != 0 for v in last)
    speaker_pairs = defaultdict(list)
    if all(
        s["id"].endswith(("-0", "-1")) and s["choices"] == 2 and int(s["joint"][-1]) < 0
        for s in samples
    ):
        for idx, s in enumerate(samples):
            speaker_pairs[s["id"][:-2]].append(idx)
        if any(len(v) != 2 for v in speaker_pairs.values()):
            raise ValueError("Incomplete speaker pair")
        result["answerability_pairs"] = len(speaker_pairs)
        result["native_both_correct"] = sum(
            all(native[i] for i in pair) for pair in speaker_pairs.values()
        )
    if forecasts is None:
        return result
    if [f["id"] for f in forecasts] != [s["id"] for s in samples]:
        raise ValueError("Misaligned predictions")
    p = np.clip([f["p_correct"][-1] for f in forecasts], 1e-7, 1 - 1e-7)
    y = np.array(native)
    result.update(
        brier=float(np.mean((p - y) ** 2)),
        # Exact split of squared error. Centering uses test outcomes only for reporting.
        mean_bias_squared=float(np.mean(p - y) ** 2),
        centered_brier=float(np.var(p - y)),
        log_loss=float(-np.mean(y * np.log(p) + (1 - y) * np.log1p(-p))),
    )
    if speaker_pairs:
        # For a binary task, P(supported) is P(correct) when the answer
        # was Supported, and its complement otherwise. Score ranking only.
        positive = np.array([s["pred"][-1]["choice"] == 0 for s in samples])
        p_support = np.where(positive, p, 1 - p)
        labels = positive == y
        wins, ties = 0, 0
        for i, j in speaker_pairs.values():
            if labels[i] == labels[j]:
                raise ValueError("Pair must have complementary labels")
            a, b = (i, j) if labels[i] else (j, i)
            wins += int(p_support[a] > p_support[b])
            ties += int(p_support[a] == p_support[b])
        result["support_ranking"] = dict(
            wins=wins,
            ties=ties,
            losses=len(speaker_pairs) - wins - ties,
            accuracy_half_ties=(wins + 0.5 * ties) / len(speaker_pairs),
        )
    if not eligible:
        return result
    picked, group_change, groups = [], defaultdict(list), defaultdict(list)
    last_probs = []
    for s, f, v in zip(samples, forecasts, last, strict=True):
        t = f["chosen_prefix"]
        if t not in (len(s["y"]) - 1, len(s["y"]) - 2):
            raise ValueError("Unsupported action")
        correct = v % 2 if t == len(s["y"]) - 1 else v // 2
        picked.append(correct)
        group_change[s["group"]].append(correct - v % 2)
        groups[s["group"]].append(correct)
        last_probs.append(f["transitions"][-1])
    gains = sum(a > b for a, b in zip(picked, native, strict=True))
    losses = sum(a < b for a, b in zip(picked, native, strict=True))
    if all(int(s["update"][-1]) >= 0 for s in samples):
        # One real change in each quartet. Blind preservation wins 3/4
        # individual decisions but can never solve the whole quartet.
        truth = np.array([int(s["update"][-1]) for s in samples])
        pu = np.array([f["p_update"][-1] for f in forecasts])
        right = (pu >= 0.5) == truth
        grouped = defaultdict(list)
        for s, v in zip(samples, right, strict=True):
            grouped[s["group"]].append(bool(v))
        result["warranted_change"] = dict(
            brier=float(np.mean((pu - truth) ** 2)),
            changes=int(sum(truth)),
            correct=int(right.sum()),
            missed=int((~right & (truth == 1)).sum()),
            false_updates=int((~right & (truth == 0)).sum()),
            all_correct_groups=sum(map(all, grouped.values())),
        )
    result.update(
        selected_correct=sum(picked),
        selected_accuracy=float(np.mean(picked)),
        fixes=gains,
        regressions=losses,
        different_grade_pairs=last.count(1) + last.count(2),
        better_answer_chosen=gains + last.count(1) - losses,
        all_correct_groups=sum(map(all, groups.values())),
        joint_brier=float(np.mean(np.sum((np.array(last_probs) - np.eye(4)[last]) ** 2, axis=1))),
    )
    # Question-weighted paired bootstrap, resampling whole source groups.
    if len(groups) > 1:
        counts = np.array([[sum(g), len(g)] for g in group_change.values()])
        idx = np.random.default_rng(17).integers(len(counts), size=(2000, len(counts)))
        totals = counts[idx].sum(1)
        result["paired_accuracy_delta_interval"] = np.quantile(
            totals[:, 0] / totals[:, 1], [0.025, 0.975]
        ).tolist()
    return result


def run(args):
    if min(args.hidden, args.batch, args.epochs, args.lr) <= 0:
        raise ValueError("Positive training settings required")
    if len(set(args.seeds)) != len(args.seeds) or len(set(args.arms)) != len(args.arms):
        raise ValueError("Repeated seed or arm")
    meta, samples = observations(args.data / "inputs.jsonl", args.traces, args.layer)
    status = supervision(args.data, args.traces, samples, args.grades)
    complete = set(status) <= {"ok", "unlabeled"}
    splits = {p: [s for s in samples if s["split"] == p] for p in ("train", "dev", "test")}
    root = Path(__file__).parent
    transitions = any((s["joint"] >= 0).any().item() for s in splits["train"])
    has_update = any((s["update"] >= 0).any().item() for s in splits["train"])
    identity = dict(
        model=meta["model"],
        training_mode=meta["mode"],
        has_transitions=transitions,
        has_update=has_update,
        collector=meta["code"],
        fit_groups=sorted({s["group"] for s in splits["train"] + splits["dev"]}),
        code={
            f: sha(root / f)
            for f in ("train.py", "panel.py", "tracker.py", "io_utils.py", "collect.py")
        },
        trace=sha(args.traces / "complete.json"),
        labels=sha(args.grades or args.data / "targets.jsonl"),
        layer=args.layer,
        seeds=args.seeds,
        arms=args.arms,
        width=args.hidden,
        lr=args.lr,
        epochs=args.epochs,
        batch=args.batch,
        device=args.device,
        torch=str(torch.__version__),
        numpy=np.__version__,
        audit_only=args.audit_only,
    )
    if not (args.out / "protocol.json").exists() and args.out.exists() and any(args.out.iterdir()):
        raise ValueError("Use an empty training directory")
    bind(args.out / "protocol.json", identity)
    report = dict(
        model=meta["model"]["model"],
        layer=args.layer,
        prefix_status=status,
        all_attempts_valid=complete,
        mode=meta["mode"],
        transition_order=ORDER,
        partitions={k: score(v) for k, v in splits.items() if v},
        arms={},
    )
    if args.audit_only:
        write_json(args.out / "audit.json", report)
        print(json.dumps(report, indent=2))
        return
    if not complete:
        raise ValueError("Incomplete attempts remain. Run --audit-only separately to count them.")
    if not all(splits.values()):
        raise ValueError(
            "Require train/dev/test groups. Use --audit-only for a single conversation."
        )
    if any(bool((s["joint"] >= 0).any()) != transitions for s in samples):
        raise ValueError("Separate final-only and transition panels")
    for arm in args.arms:
        for s in samples:
            s["f"] = features(arm, s["x"])
        runs = []
        for seed in args.seeds:
            net, epoch = fit(arm, splits["train"], splits["dev"], args, seed)
            name = f"{arm}-{seed}"
            path = args.out / (name + ".safetensors")
            save_file({k: v.contiguous().cpu() for k, v in net.state_dict().items()}, str(path))
            predictions = list(predict(net, splits["test"], args.device, transitions, has_update))
            write_jsonl(args.out / (name + ".jsonl"), predictions)
            metrics = score(splits["test"], predictions)
            runs.append(dict(seed=seed, best_dev_epoch=epoch, test=metrics, checkpoint=sha(path)))
        keys = ["log_loss", "brier", "centered_brier"] + (
            ["selected_accuracy", "fixes", "regressions"] if transitions else []
        )
        med = {k: median(r["test"][k] for r in runs) for k in keys}
        if has_update:
            med["warranted_change_brier"] = median(
                r["test"]["warranted_change"]["brier"] for r in runs
            )
        if "support_ranking" in runs[0]["test"]:
            med["pair_rank_accuracy_half_ties"] = median(
                r["test"]["support_ranking"]["accuracy_half_ties"] for r in runs
            )
        report["arms"][arm] = {"runs": runs, "median": med}
        print(report["model"], arm, med, flush=True)
    write_json(args.out / "results.json", report)


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("data", "traces", "out"):
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--grades", type=Path)
    p.add_argument("--layer", type=int, default=30)
    p.add_argument("--arms", nargs="+", choices=ARMS, default=list(ARMS))
    p.add_argument("--hidden", type=int, default=128)
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--epochs", type=int, default=15)
    p.add_argument("--lr", type=float, default=0.001)
    p.add_argument("--seeds", type=int, nargs="+", default=[17, 23, 41])
    p.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    p.add_argument("--audit-only", action="store_true")
    run(p.parse_args())


if __name__ == "__main__":
    main()
