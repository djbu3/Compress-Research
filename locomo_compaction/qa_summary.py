"""Check raw scores, aggregate endpoint QA, bootstrap paired conversation differences."""
import argparse
from collections import defaultdict
import csv
import itertools
import json
from pathlib import Path
import numpy as np

from qa import digest, prompt
from qa_batch import discover
from scorer import score_many

SEED = 17
REPS = 2000
METRICS = {"qa14":(1,2,3,4), "cat1":(1,), "cat2":(2,), "cat3":(3,), "cat4":(4,), "cat5":(5,)}


def write_csv(output, name, rows, empty_fields=()):
    with (output/name).open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]) if rows else empty_fields)
        writer.writeheader()
        writer.writerows(rows)


def read_verified(folder,ep):
    qa_path = Path("qa")/folder/ep["conv"]/(ep["arm"]+"_"+ep["track"]+".jsonl")
    mem = json.loads(Path(ep["endpoint"]).read_text())["memory"]
    qas = json.loads(Path(f"offline/{ep['conv']}.json").read_text())
    rows = [json.loads(line) for line in qa_path.read_text().splitlines()]
    rows.sort(key=lambda r:r["qid"])
    if [r["qid"] for r in rows] != list(range(len(qas))) or len(qas)!=ep["n"]:
        raise ValueError(f"Incomplete QA {qa_path}")
    scores = score_many(qas, [r["prediction"] for r in rows])
    for q,r,s in zip(qas,rows,scores,strict=True):
        if (r["score"]!=s or r["question"]!=q["question"] or r["category"]!=q["category"] or
            r["prompt_sha256"]!=digest(prompt(mem,q["question"])) or
            any(r[k]!=ep[k] for k in ("memory_sha256","conv","arm","track")) or
            (r.get("error") and (s!=0 or r["prediction"]!=""))):
            raise ValueError((str(qa_path),r["qid"],"score, prediction or identity mismatch"))
    return rows


def interval(values):
    """Percentile interval on conversation units or paired conversation differences."""
    n = len(values)
    if n<2:
        return (None,None)
    v = np.asarray(values,dtype=float)
    draws = np.random.default_rng(SEED).integers(n,size=(REPS,n))
    return tuple(map(float,np.quantile(v[draws].mean(axis=1),[.025,.975])))


def by_conv(ep,rows):
    result = {k:ep[k] for k in ("track","arm","conv","n")}
    result.update(errors=sum(bool(r.get("error")) for r in rows),
                  in_tokens=sum(r["in_tokens"] for r in rows),out_tokens=sum(r["out_tokens"] for r in rows),
                  summed_request_seconds=sum(r["seconds"] for r in rows))
    for metric,categories in METRICS.items():
        values = [r["score"] for r in rows if r["category"] in categories]
        result[metric+"_n"] = len(values)
        result[metric+"_sum"] = sum(values)
        result[metric] = sum(values)/len(values) if values else None
    result["qa14_abstentions"] = sum(r["category"]!=5 and
        ("not mentioned" in r["prediction"].lower() or "no information available" in r["prediction"].lower())
        for r in rows)
    return result


def summarize(per_conv):
    grouped = defaultdict(dict)
    for r in per_conv:
        grouped[(r["track"],r["arm"])][r["conv"]] = r
    table, pairs, diffs = [], [], []
    for (track,arm), group in sorted(grouped.items()):
        for metric in METRICS:
            valid = [g for g in group.values() if g[metric] is not None]
            if not valid:
                continue
            v = [g[metric] for g in valid]
            lo,hi = interval(v)
            total = sum(g[metric+"_sum"] for g in valid)
            n = sum(g[metric+"_n"] for g in valid)
            table.append(dict(track=track,arm=arm,metric=metric,conversations=len(valid),questions=n,
                              score_sum=total,micro=total/n,macro=float(np.mean(v)),lo95=lo,hi95=hi,
                              worst_conv=valid[int(np.argmin(v))]["conv"],worst=min(v)))
    for track in sorted({t for t,_ in grouped}):
        for a,b in itertools.permutations(sorted(a for t,a in grouped if t==track),2):
            left,right = grouped[(track,a)],grouped[(track,b)]
            matched = sorted(left.keys() & right.keys())
            for metric in METRICS:
                ds = []
                for c in matched:
                    x,y = left[c][metric],right[c][metric]
                    if x is None or y is None:
                        continue
                    delta = 100*(x-y)
                    ds.append(delta)
                    diffs.append(dict(track=track,arm=a,reference=b,metric=metric,conv=c,difference_pp=delta))
                if ds:
                    lo,hi = interval(ds)
                    decision = None
                    if metric=="qa14":
                        decision = "INCONCLUSIVE"
                        if lo is not None and lo>=-2:
                            decision = "MEETS_QA_MARGIN"
                        elif hi is not None and hi< -2:
                            decision = "BELOW_QA_MARGIN"
                    pairs.append(dict(track=track,arm=a,reference=b,metric=metric,n_pairs=len(ds),
                                      mean_pp=float(np.mean(ds)),lo95_pp=lo,hi95_pp=hi,qa14_2pp=decision))
    return table,pairs,diffs


def report(folder,split):
    endpoints,skips = discover(folder,split)
    if not endpoints:
        raise ValueError("No eligible endpoints")
    dest = Path("qa")/folder/split
    dest.mkdir(exist_ok=True,parents=True)
    per_conv = [by_conv(ep,read_verified(folder,ep)) for ep in endpoints]
    table,pairs,diffs = summarize(per_conv)
    write_csv(dest,"qa_per_conversation.csv",per_conv)
    write_csv(dest,"qa_scores.csv",table)
    write_csv(dest,"qa_paired.csv",pairs,["track","arm","reference","metric","n_pairs","mean_pp","lo95_pp","hi95_pp","qa14_2pp"])
    write_csv(dest,"qa_differences.csv",diffs,["track","arm","reference","metric","conv","difference_pp"])
    cohort = json.loads(Path("split_manifest.json").read_text())[split]
    missing = {arm+"_"+track:sorted(set(cohort)-{r["conv"] for r in per_conv if (r["arm"],r["track"])==(arm,track)})
               for arm,track in sorted({(r["arm"],r["track"]) for r in per_conv})}
    info = dict(bootstrap="Percentile 95%, paired at conversation level for differences, no multiplicity correction.",
                replicates=REPS,seed=SEED,unit="qa_scores and qa_per_conversation on [0,1]. Paired comparisons in percentage points.",
                missing_conversations=missing,skipped=skips,
                eligibility="All final questions for completed chains, failures count as zero. Zero-count categories omitted from means.",
                caution="Differences use pairwise intersection. Incomplete panels are descriptive only. Summed request durations are not wall time.")
    (dest/"qa_info.json").write_text(json.dumps(info,indent=2)+"\n")
    for row in table:
        if row["metric"] in ("qa14","cat5"):
            print(json.dumps(row))
    for row in pairs:
        if row["metric"] == "qa14":
            print(json.dumps(row))
    return table,pairs,diffs


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    parser.add_argument("--split",choices=("dev","eval"),required=True)
    args = parser.parse_args()
    report(args.folder,args.split)
