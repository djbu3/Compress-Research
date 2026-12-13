"""Counterfactual value of a single redundant row in irreversible row selection."""
import itertools
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time
import sys
import platform
import resource
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from study import (WIDTHS, FAMILIES, make_history, patterns, compress, update,
                   encode, decode, write_csv)

CUT = 10
STOP = 18
PERMS = list(itertools.permutations(range(4)))


def history(family, seed):
    if family != 'designed':
        return tuple(make_history(family, seed, STOP))
    cols = PERMS[seed]
    rows = ["0000","0100","1000","0120","1002"] * 2 + ["1122"] * (STOP-CUT)
    return tuple(tuple(row[c] for c in cols) for row in rows)


def check(blob, prefix, k):
    rows = decode(blob)
    assert rows[-1] == prefix[-1]
    assert set(rows) <= set(prefix)
    assert patterns(rows,k) == patterns(prefix,k)


def begin(previous, row, k):
    # No side history. Previous state contains all distinct rows through CUT-1.
    available = decode(previous) + (row,)
    selected = compress(available, k, "exact")
    rejected = sorted(set(available) - set(decode(selected)))
    return selected, rejected


def augment(blob, candidate):
    if candidate is None:
        return blob
    kept = decode(blob)
    assert candidate not in kept
    return encode(tuple(sorted(kept[:-1] + (candidate,))) + kept[-1:])


def score(blob, row, k):
    supports = [patterns((r,),k) for r in decode(blob)]
    freq = Counter(p for group in supports for p in group)
    shared = patterns((row,),k)
    counts = [sum(freq[p] == 1 for p in shared & group) for group in supports]
    numerator = sum(a * b for a, b in itertools.combinations(counts,2))
    return numerator / (1 + len(encode(row)))


def choose(blob, options, k):
    return min(options, key=lambda r:(-score(blob,r,k),len(encode(r)),r),
               default=None)


def metrics(lens):
    assert len(lens) == STOP
    return dict(final=lens[-1], peak=max(lens[CUT-1:]), area=sum(lens[CUT-1:]),
                full_peak=max(lens), full_area=sum(lens), initial=lens[CUT-1],
                next=lens[CUT], **{f"t{t}":v for t,v in enumerate(lens,1)})


def branch(start, earlier, h, k, lower):
    state = start
    lens = earlier.copy()
    check(state, h[:CUT], k)
    lens.append(len(state))
    for t in range(CUT,STOP):
        state = update(state,h[t],k,"exact")
        check(state,h[:t+1],k)
        lens.append(len(state))
    assert all(a >= b for a,b in zip(lens,lower,strict=True))
    return metrics(lens)


def references(h,k):
    sizes = {key:[] for key in ('ordered','distinct','rolling','offline')}
    blobs = {key:b"[]" for key in sizes}
    for t,r in enumerate(h,1):
        blobs['ordered'] = encode(decode(blobs['ordered'])+(r,))
        blobs['distinct'] = update(blobs['distinct'],r,k,"distinct")
        blobs['rolling'] = update(blobs['rolling'],r,k,"exact")
        blobs['offline'] = compress(h[:t],k,"exact")
        if t == CUT-1:
            previous = blobs['distinct']
        for key,blob in blobs.items():
            check(blob,h[:t],k)
            sizes[key].append(len(blob))
            assert len(blobs['offline']) <= len(blob)
    return previous, sizes


def mean_entry(data):
    return {key:mean(x[key] for x in data) for key in data[0]}


OBJECTIVES = ("final","peak","area","full_peak","full_area","initial","next")


def trial(family,seed,k):
    h = history(family,seed)
    previous, sizes = references(h,k)
    base, options = begin(previous,h[CUT-1],k)
    heuristic = choose(base,options,k)
    common = dict(family=family,seed=seed,k=k,choices=len(options))
    # Only after all deployable actions are fixed, evaluate their trajectories.
    trajectories = {r:branch(augment(base,r), sizes["distinct"][:CUT-1],
                             h,k,sizes["offline"]) for r in [None]+options}
    ref = trajectories[None]
    assert ref["initial"] == sizes["offline"][CUT-1]
    alternate = []
    for r in options:
        x = trajectories[r]
        assert x['initial']-ref['initial'] == 1 + len(encode(r))
        assert x['next'] <= ref['next']    # Enlarged feasible set at the next step.
        alternate.append(dict(**common,row=encode(r).decode(),score=score(base,r,k),
                              selected=int(r==heuristic),**x,
                              **{"saved_"+m:ref[m]-x[m] for m in OBJECTIVES}))
    out = []
    def add(policy,x,r=None):
        out.append(dict(**common, policy=policy, row=encode(r).decode() if r else "",
                        **x, **{"saved_"+m:ref[m]-x[m] for m in OBJECTIVES}))
    for policy, series in sizes.items():
        add(policy,metrics(series))
    add("skip",ref)
    add("heuristic",trajectories[heuristic],heuristic)
    add("uniform",mean_entry([trajectories[r] for r in options] or [ref]))
    for primary, secondary in (("area","final"),("final","area")):
        r = min(trajectories,key=lambda r:(trajectories[r][primary],
                                           trajectories[r][secondary],r is not None,r))
        add("best_"+primary, trajectories[r],r)
    return alternate,out


def report(alternate,policies):
    cand_rows, pol_rows = [], []
    cells = [(f,k) for f in FAMILIES for k in WIDTHS] + [("stochastic",0),("designed",1)]
    for f,k in cells:
        def matches(x):
            if f == "stochastic":
                return x["family"] in FAMILIES
            return x["family"] == f and x["k"] == k
        a = [x for x in alternate if matches(x)]
        p = [x for x in policies if matches(x)]
        eligible = sum(x["choices"] > 0 and x["policy"] == "skip" for x in p)
        common = dict(family=f,k=k,cases=len(p)//9,eligible=eligible,candidates=len(a))
        row = common.copy()
        for key in OBJECTIVES:
            diff = [x["saved_"+key] for x in a]
            row[key+"_win"] = sum(v>0 for v in diff)
            row[key+"_loss"] = sum(v<0 for v in diff)
            row[key+"_tie"] = sum(v==0 for v in diff)
            row[key+"_avg_save"] = mean(diff) if diff else ""
        row["both_win"] = sum(x["saved_final"]>0 and x["saved_area"]>0 for x in a)
        cand_rows.append(row)
        for policy in dict.fromkeys(x["policy"] for x in p):
            samples = [x for x in p if x["policy"] == policy]
            row = dict(**common,policy=policy)
            for key in OBJECTIVES:
                row[key] = mean(x[key] for x in samples)
                vals = [x["saved_"+key] for x in samples]
                row[key+"_win"] = sum(v>0 for v in vals)
                row[key+"_loss"] = sum(v<0 for v in vals)
                row[key+"_avg_save"] = mean(vals)
            pol_rows.append(row)
    write_csv("by_candidate.csv",cand_rows)
    write_csv("by_policy.csv",pol_rows)


def main():
    started, cpu = perf_counter(), process_time()
    candidates = []
    policies = []
    for family in (*FAMILIES, "designed"):
        for k in (WIDTHS if family != "designed" else (1,)):
            t = perf_counter()
            for seed in range(24):
                a,p = trial(family,seed,k)
                candidates.extend(a)
                policies.extend(p)
            print(f"{family} k={k} {perf_counter()-t:.4f} wall seconds",flush=True)
    write_csv("candidates.csv",candidates)
    write_csv("policies.csv",policies)
    report(candidates,policies)
    print(platform.python_version(),platform.machine())
    print("process peak KiB (Linux)", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print("wall seconds",perf_counter()-started)
    print("CPU seconds",process_time()-cpu)


if __name__ == "__main__":
    main()
