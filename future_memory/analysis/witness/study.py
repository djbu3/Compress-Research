"""Width-limited reference tests, CPython standard library only."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter_ns as ns
import csv
import json
import platform
import random
import resource
import zlib

VOCAB = (
    ("Park", "North hall", "Gallery", "Annex", "Stage", "River center"),
    ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat"),
    ("8 AM", "noon", "4 PM", "8 PM", "6:30", "10 AM"),
    ("Ari", "Jayne", "Lou", "Mei", "Sandy", "Emil"),
)
WIDTHS = (1, 2, 3)
FAMILIES = ("binary", "edits", "diverse")
MODES = ("distinct", "latest", "greedy", "exact", "online_greedy", "online_exact")
COLS = {k: tuple(combinations(range(4), k)) for k in range(1, 5)}


def encode(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def decode(blob):
    return tuple(map(tuple, json.loads(blob)))


def make_history(family, seed, n=18):
    size = {"binary": 2, "edits": 3, "diverse": 6}[family]
    rng = random.Random(seed)
    row = [rng.choice(field[:size]) for field in VOCAB]
    for t in range(n):
        if t and family == "edits":
            field = rng.randrange(4)
            row[field] = rng.choice(VOCAB[field][:size])
        elif t:
            row = [rng.choice(field[:size]) for field in VOCAB]
        yield tuple(row)


def patterns(rows, k):
    return {(cols, tuple(row[c] for c in cols)) for row in rows for cols in COLS[k]}


def query(blob, cols, values):
    return any(all(row[c] == v for c, v in zip(cols, values, strict=True))
               for row in decode(blob))


def compress(rows, k, mode):
    current = rows[-1]
    others = tuple(sorted(set(rows) - {current}))
    if mode == "latest":
        return encode((current,))
    if mode == "distinct":
        return encode(others + (current,))
    # Bit positions encode only projections of input records absent in current.
    required = sorted(patterns(others, k) - patterns((current,), k))
    if not required:
        return encode((current,))
    costs = [len(encode(r)) + 1 for r in others]
    options = [[] for _ in required]
    masks = [0] * len(others)
    for i, r in enumerate(others):
        present = patterns((r,), k)
        for j, pat in enumerate(required):
            if pat in present:
                options[j].append(i)
                masks[i] |= 1 << j
    pivot_order = sorted(range(len(required)), key=lambda j: len(options[j]))
    remaining = (1 << len(required)) - 1
    if mode == "greedy":
        selected = []
        while remaining:
            i = max(range(len(others)),
                    key=lambda h: (masks[h] & remaining).bit_count() / costs[h])
            selected.append(i)
            remaining &= ~masks[i]
    elif mode == "exact":
        @cache
        def solve(missing):
            if not missing:
                return 0, ()
            j = next(j for j in pivot_order if missing & (1 << j))
            candidates = []
            for i in options[j]:
                c, rest = solve(missing & ~masks[i])
                candidates.append((c + costs[i], (i,) + rest))
            return min(candidates)
        _, selected = solve(remaining)
        solve.cache_clear()
    else:
        raise ValueError(mode)
    return encode(tuple(others[i] for i in sorted(selected)) + (current,))


def update(previous, incoming, k, mode):
    return compress(decode(previous) + (incoming,), k, mode)


def pair_errors(rows):
    # All Cartesian pairs of observed values are predicted by field marginals.
    sizes = [len(set(col)) for col in zip(*rows)]
    predicted = sum(a*b for a, b in combinations(sizes, 2))
    correct = len(patterns(rows, 2))
    return predicted - correct, predicted


def run_case(history, k):
    state = {m: b"[]" for m in MODES}
    elapsed, traffic = Counter(), Counter()
    misses = Counter()
    for t, incoming in enumerate(history, 1):
        prefix = history[:t]
        gold = patterns(prefix, k)
        for m in MODES:
            start = ns()
            if m.startswith("online_"):
                state[m] = update(state[m], incoming, k, m[7:])
            else:
                state[m] = compress(prefix, k, m)
            elapsed[m] += ns() - start
            traffic[m] += len(state[m])
            rows = decode(state[m])
            got = patterns(rows, k)
            assert rows[-1] == incoming and set(rows) <= set(prefix)
            assert got <= gold
            misses[m] += len(gold - got)
            if m != "latest":
                assert gold == got
        assert all(len(state["exact"]) <= len(state[m])
                   for m in MODES if m != "latest")
    return state, elapsed, traffic, misses


def record_case(history, k, family, seed):
    state, elapsed, traffic, misses = run_case(history, k)
    faux, total = pair_errors(history)
    common = dict(family=family, seed=seed, k=k, false_pairs=faux, all_pairs=total,
                  full_log_bytes=len(encode(history)),
                  zlib_log_bytes=len(zlib.compress(encode(history), 9)))
    # Query workload includes combinations never jointly observed.
    workload = [(c, tuple(history[(step + i) % len(history)][f] for i, f in enumerate(c)))
                for step in range(4) for c in COLS[k]]
    gold = patterns(history, k)
    for m, blob in state.items():
        start = ns()
        replies = [query(blob, c, v) for c, v in workload]
        latency = ns() - start
        target = [(c, v) in gold for c, v in workload]
        if m != "latest":
            assert replies == target
        yield dict(**common, mode=m, final_bytes=len(blob), rows=len(decode(blob)),
                   zlib_bytes=len(zlib.compress(blob, 9)), written_bytes=traffic[m],
                   missed_projections=misses[m], build_ns=elapsed[m],
                   lookup_ns=latency, queries=len(workload),
                   query_errors=sum(a != b for a, b in zip(target, replies)))


def summarize(records):
    groups = defaultdict(list)
    for r in records:
        groups[(r["family"], r["k"])].append(r)
    for (family, k), group in groups.items():
        line = dict(family=family, k=k)
        for m in MODES:
            runs = [r for r in group if r["mode"] == m]
            for key in ("final_bytes", "zlib_bytes", "written_bytes",
                        "missed_projections", "rows", "build_ns", "lookup_ns"):
                vals = [r[key] / (18 if key == "build_ns" else
                                  r["queries"] if key == "lookup_ns" else 1)
                        for r in runs]
                line[m + "_" + key] = round(sum(vals) / len(vals), 3)
        for m in ("exact", "online_exact", "online_greedy"):
            cases = [r for r in group if r["mode"] == m]
            exact = [r for r in group if r["mode"] == "exact"]
            gaps = [a["final_bytes"] - b["final_bytes"]
                    for a,b in zip(cases, exact, strict=True)]
            line[m + "_above_opt"] = sum(v > 0 for v in gaps)
            line[m + "_max_gap"] = max(gaps)
        for key in ("false_pairs", "all_pairs", "full_log_bytes", "zlib_log_bytes"):
            line[key] = sum(r[key] for r in cases)
        yield line


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def main():
    started = ns()
    records = []
    for family in FAMILIES:
        for k in WIDTHS:
            start = ns()
            for seed in range(24):
                history = tuple(make_history(family, seed))
                records.extend(record_case(history, k, family, seed))
            print(f"{family} k={k} {(ns() - start) / 1e9:.4f} s", flush=True)
    write_csv("per_case.csv", records)
    summary = list(summarize(records))
    write_csv("summary.csv", summary)
    print(platform.python_version(), platform.machine(), "zlib", zlib.ZLIB_RUNTIME_VERSION)
    print("process peak KiB (Linux)", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print("elapsed seconds", (ns() - started) / 1e9)


if __name__ == "__main__":
    main()
