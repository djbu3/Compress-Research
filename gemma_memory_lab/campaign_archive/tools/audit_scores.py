"""Recalculate paired results from text-free rows without any benchmark data."""
from collections import defaultdict, Counter
from pathlib import Path
import csv
import gzip
import json
import tarfile
from snapshot import LAB, ARCH, STUDY
from gemma_memory_lab.metrics import paired_comparison


def table(name):
    with gzip.open(ARCH/"index"/(name+".csv.gz"),"rt") as f:
        yield from csv.DictReader(f)


def get(name):
    return json.loads((LAB/STUDY/(name+".json")).read_bytes())


def num(s):
    return float(s) if s else None


def check():
    with tarfile.open(ARCH/"payload/numeric.tar.gz") as src:
        ids = json.load(src.extractfile("reconstructed/group_order.json"))
    order = {v:f"group{i:06}" for i,v in enumerate(ids)}
    groups = defaultdict(dict)
    verdicts = defaultdict(list)
    raw = {}
    valid = {"CORRECT":1, "WRONG":0, "0":0, "0.5":.5, "1":1, "INVALID":None}
    nraw = 0
    for row in table("raw_rows"):
        nraw += 1
        if row["verdict"]:
            verdicts[row["job"],row["input_sha256"]].append(valid[row["verdict"]])
        elif row["study"]=="current":
            raw[row["role"],row["job"],int(row["row"])] = row["text_sha256"]
    assert nraw==74991
    splits = {}
    with (ARCH/"index/splits.csv").open() as f:
        for r in csv.DictReader(f):
            splits[r["panel"],r["row"]] = (r["qid_sha256"],r["group_sha256"],r["split"])
    for r in table("answer_audit"):
        t = r["table"]
        q,g,split = splits[r["panel"],r["row"]]
        assert (q,g) == (r["qid_sha256"],r["group_sha256"])
        r["split"] = split
        bucket=groups[t,r["arm"],r["benchmark"]]
        assert q not in bucket
        bucket[q] = r
    assert sum(map(len,groups.values()))==7584
    checks = 0

    def verify(summary, xs, ys, field, strict=False):
        nonlocal checks
        assert list(xs)==list(ys)
        pairs=[]
        for q,x in xs.items():
            y=ys[q]
            v,w = num(x[field]),num(y[field])
            if strict:
                v,w = [None if a is None else int(a==1) for a in (v,w)]
            pairs.append(dict(qid=q,group_id=order[x["group_sha256"]],
                         status="ok" if v is not None else "error",score=v,
                         baseline_status="ok" if w is not None else "error",baseline_score=w))
        stats=paired_comparison(pairs)
        stats.update(n=len(pairs),correct=sum(x["score"] or 0 for x in pairs),
                     failed=sum(x["score"] is None for x in pairs))
        for key in ("n","correct","failed","fixes","regressions","paired_n","source_groups","complete","ci95_pp"):
            if key in summary:
                assert summary[key]==stats[key],(key,summary[key],stats[key])
        checks+=1

    for t,shared in (("screen","shared_dev"),("repeat_panel","shared_dev"),
                     ("confirmation","shared_reserved"),("fixed_dev","shared_fixed_dev"),
                     ("fixed_reserved","shared_fixed_reserved"),("sets_first",None),("sets_repeat",None)):
        gold=get(t)
        for arm,suites in gold.items():
            for suite,ref in suites.items():
                rows=groups[t,arm,suite]
                base=groups[t,next(iter(gold)),suite]
                for x in rows.values():
                    role,panel,idx,h = x["role"],x["panel"],int(x["row"]),x["judge_request_sha256"]
                    assert raw[role,arm,idx]==x["text_sha256"]
                    if not h:
                        assert not x["primary"] and not x["repeat"] and x["status"]!="ok"
                        continue
                    assert verdicts[role+"_"+arm,h]==[num(x["primary"])]
                    if shared:
                        votes=[verdicts[f"vote_{role}_{panel}_{k}",h][0] for k in range(3)]
                        assert num(x["repeat"])==(int(sum(votes)>=2) if None not in votes else None)
                verify(ref,rows,base,"primary")
                if shared:
                    verify(get(shared)[t][arm][suite],rows,base,"repeat")

    for name in ("intent","transport","external"):
        tags={"intent":"intent_vote","transport":"transport_check","external":"external_vote"}
        for (panel,arm,suite),rows in groups.items():
            if panel!=name:
                continue
            for x in rows.values():
                values,more=[],[]
                for h in filter(None,x["judge_request_sha256"].split("|")):
                    votes=verdicts[name,h]+verdicts[tags[name],h]
                    assert len(votes)==(1 if x["split"]=="fit" else 3)
                    values.append(votes[0])
                    more.append(next((v for v in (0,.5,1) if votes.count(v)>len(votes)/2),None))
                for field,v in (("primary",values),("repeat",more)):
                    assert num(x[field])==(sum(v)/len(v) if v and None not in v else None)
            for field in ("primary","repeat"):
                mode="primary" if field=="primary" else "majority"
                if name=="external":
                    ref=get("external_scores")[mode]["answers"][arm]["vs_recall"]
                    verify(ref,rows,groups[name,"recall",suite],field,True)
                elif name=="intent":
                    ref=get("intent_"+("scores" if mode=="primary" else "repeat"))[suite]["all"]["answers"][arm]
                    verify(ref,rows,groups[name,"recall",suite],field)
                else:
                    ref=get("transport_"+("scores" if mode=="primary" else "repeat"))[suite]
                    for split in ("fit","test"):
                        def subset(k):
                            return {q:x for q,x in groups[name,k,suite].items() if x["split"]==split}
                        verify(ref[split]["answers"][arm],subset(arm),subset("chrono"),field)
    print("Verified",checks,"paired cells from the archived question rows")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    check()
